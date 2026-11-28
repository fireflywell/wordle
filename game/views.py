
from django.shortcuts import render, redirect
from .models import Word
import random


def home(request):
    if request.method == 'POST' and 'new_game' in request.POST:
        request.session.flush()
        return redirect('home')

    if 'secret_word' not in request.session:
        words = list(Word.objects.values_list('word', flat=True))
        request.session['secret_word'] = random.choice(words)
        request.session['guesses'] = []

    secret_word = request.session['secret_word']
    guesses = request.session.get('guesses', [])
    result = ''

    if request.method == 'POST':
        guess = request.POST.get('guess', '').lower()

        if len(guess) == 5 and guess.isalpha() and len(guesses) < 6:
            colors = ['gray'] * 5
            remaining = {}

            for i in range(5):
                if guess[i] == secret_word[i]:
                    colors[i] = 'green'
                else:
                    remaining[secret_word[i]] = remaining.get(secret_word[i], 0) + 1

            for i in range(5):
                if colors[i] == 'gray' and remaining.get(guess[i], 0) > 0:
                    colors[i] = 'yellow'
                    remaining[guess[i]] -= 1

            guesses.append([
                {'letter': guess[i], 'color': colors[i]}
                for i in range(5)
            ])

            request.session['guesses'] = guesses

            if guess == secret_word:
                result = 'You won!'
            elif len(guesses) == 6:
                result = f'Game over! The word was {secret_word}.'

    return render(request, 'game.html', {
        'guesses': guesses,
        'result': result,
    })
