from flask import Flask, render_template, request, redirect, url_for, session
import random

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Required for session management

def generate_secret_number():
    """Generate a random 3-digit number with unique digits."""
    digits = random.sample(range(10), 3)
    return ''.join(map(str, digits))

def calculate_cows_and_bulls(secret, guess):
    """Calculate the number of cows and bulls for a guess."""
    cows = 0
    bulls = 0
    secret_list = list(secret)
    guess_list = list(guess)

    # First, count bulls
    for i in range(3):
        if guess_list[i] == secret_list[i]:
            bulls += 1
            # Mark the digit as used to avoid counting it as a cow
            secret_list[i] = None
            guess_list[i] = None

    # Then, count cows
    for i in range(3):
        if guess_list[i] is not None and guess_list[i] in secret_list:
            cows += 1
            # Mark the digit as used to avoid counting it again
            secret_list[secret_list.index(guess_list[i])] = None

    return cows, bulls

@app.route('/')
def home():
    """Render the home page with game instructions."""
    return render_template('home.html')

@app.route('/play', methods=['GET', 'POST'])
def play():
    """Handle the game logic and render the play page."""
    if 'secret_number' not in session:
        session['secret_number'] = generate_secret_number()
        session['attempts'] = 0
        session['history'] = []

    message = ""
    if request.method == 'POST':
        guess = request.form.get('guess')
        if len(guess) != 3 or not guess.isdigit() or len(set(guess)) != 3:
            message = "⚠️ Invalid guess. Please enter a 3-digit number with unique digits."
        else:
            session['attempts'] += 1
            cows, bulls = calculate_cows_and_bulls(session['secret_number'], guess)
            session['history'].append((guess, cows, bulls))
            if bulls == 3:
                message = f"🎉 Congratulations! You've guessed the number {session['secret_number']} in {session['attempts']} attempts."
                session.clear()
            else:
                message = f"Your guess: {guess} | 🐮 Cows: {cows}, 🐂 Bulls: {bulls}"
                if session['attempts'] >= 7:
                    message = f"😢 Oops! You've used all 7 attempts. The number was {session['secret_number']}."
                    session.clear()

    # Calculate chances left AFTER updating attempts
    chances_left = 7 - session.get('attempts', 0)
    return render_template('play.html', message=message, history=session.get('history', []), attempts=session.get('attempts', 0), chances_left=chances_left)

@app.route('/reset')
def reset():
    """Reset the game and clear session data."""
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)