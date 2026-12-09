import random
import re


ANSWERS = {
    "ai": [
        "AI is an abbreviation for artificial intelligence. One of the ways to create AI is by providing the computer with examples so that it can recognize something new.",
        "AI involves rule-based systems and example-based systems. Machine learning implies that examples will help a model to determine its response to a new input.",
        "There are different approaches to AI, such as search and machine learning. Supervised learning means training a model on labelled examples and testing its generalization ability.",
    ],
    "agents": [
        "An agent notices what is happening around it and chooses what to do next.",
        "An agent uses observations to choose actions that bring it closer to a goal.",
        "An agent chooses actions according to a policy. Its actions can change the environment, so each new observation can affect its next decision.",
    ],
    "jobs": [
        "This depends on how you spend your daily routine. The AI may perform one task, but you decide what happens next.",
        "Different tasks in the same job may vary greatly. AI is more likely to excel at the repetitive tasks rather than those requiring judgment.",
        "I would consider the potential loss from errors in each of the tasks. The program suggesting the initial version of some document may be helpful even if the final decision requires the expertise of someone else.",
    ],
    "takeover": [
        "I wouldn't think that AI will take over the world. Just because it excels at some task does not mean that it has control over other aspects of life.",
        "The takeover by AI is not inevitable. What is important is the decisions made by people and whether they will be able to intervene if needed.",
        "I wouldn't call an AI takeover inevitable. One thing I would worry about is giving control over something important to AI without any possibility for human intervention.",
    ],
}

EXAMPLES = {
    "ai": ("Think of a math app that reads your handwriting. After seeing lots of handwritten digits, it can recognise a 7 even if yours looks different from your teacher's.",
           "Take the spam filter in your inbox. Messages marked as spam give it examples of what to look for when a new email arrives."),
    "agents": ("Picture a small robot in a maze. When its sensor detects a wall, it turns and checks whether the new path is clear.",
               "Consider a robot in a warehouse transporting a package. In case of an obstruction by a trolley, it can seek an alternative route to the same shelf."),
    "jobs": ("When it comes to the school newspaper, AI can make a shorter headline. However, it will be up to the editor to determine whether the story is accurately told.",
             "In the office setting, AI can create an invoice based on the order. But an employee familiar with the customer needs to verify that there is a special discount."),
    "takeover": ("Consider a classroom robot. It can decide where to turn, but the teacher can always stop it with the help of a switch.",
                 "For instance, AI may recommend cancelling a train. If this action has to be approved by the rail operator, AI cannot make that happen on its own."),
}
KEYWORDS = {
    "takeover": {"takeover", "world", "humanity"},
    "jobs": {"job", "jobs", "career", "work", "replace"},
    "agents": {"agent", "agents", "robot", "robots"},
    "ai": {"ai", "intelligence", "learning"},
}
VOCABULARY = {"example", "worried", "confused", "excited", "turing"}
for keywords in KEYWORDS.values():
    VOCABULARY.update(keywords)
MENU = ("Ask about AI, agents, jobs or an AI takeover. Try 'another example', 'game', "
        "'plan' or 'turing demo'. Type 'my plan' or 'my profile' to recall your details, or 'bye' to finish.")


def ask(prompt, reply_gap=2):
    answer = input(prompt + "\n\n\n> ").strip()
    print("\n" * reply_gap + "---- ", end="")
    if answer.lower() in ("bye", "quit", "exit"):
        print("Goodbye!")
        raise SystemExit
    return answer


def edit_distance(first, second):
    """Count the fewest insertions, deletions and substitutions between two words."""
    previous = list(range(len(second) + 1))
    for i, letter in enumerate(first, 1):
        row = [i]
        for j, other in enumerate(second, 1):
            substitution = previous[j - 1] + (letter != other)
            row.append(min(row[j - 1] + 1, previous[j] + 1, substitution))
        previous = row
    return previous[-1]


def clean_message(message):
    words = re.findall(r"[a-z0-9']+", message.lower().replace("’", "'"))
    for i, word in enumerate(words):
        if len(word) >= 4 and word not in VOCABULARY:
            matches = [w for w in VOCABULARY if edit_distance(word, w) == 1]
            if len(matches) == 1:
                words[i] = matches[0]
    return " ".join(words)


def number_game():
    print("Pick a number from 1 to 31. Keep it secret and I'll try to guess it.")
    low, high = 1, 31
    while low <= high:
        guess = (low + high) // 2
        clue = ask(f"Is it {guess}? Type 'higher', 'lower' or 'correct'.").lower()
        if clue == "correct":
            print(f"Got it! Your number was {guess}.")
            return
        if clue == "higher":
            low = guess + 1
        elif clue == "lower":
            high = guess - 1
        else:
            print("Please give me one of those three clues.")
    print("No number fits all those clues.")


def study_plan(level):
    times = {"short": 15, "medium": 30, "long": 50}
    while True:
        answer = ask("How many minutes do you have? You can also say short, medium or long.").lower()
        if answer in times:
            minutes = times[answer]
            if ask(f"Shall we use {minutes} minutes for a {answer} session? (yes/no)").lower() == "yes":
                break
        elif answer.isdecimal() and 2 <= int(answer) <= 240:
            minutes = int(answer)
            break
        else:
            print("Choose a session length or enter 2 to 240 minutes.")
    subject = ask("Which subject would you like to study?")
    # Membership in 'long' grows from 0 at 10 minutes to 1 at 50 minutes.
    long_session = max(0, min(1, (minutes - 10) / 40))
    short_session = 1 - long_session
    practice = round(minutes * (0.4 * short_session + 0.8 * long_session))
    advice = ["Follow a worked example.", "Try a similar task without notes.",
              "Compare two solutions and explain which one works better."]
    while True:
        plan = f"For {subject}: {minutes - practice} minutes of review and {practice} minutes of practice. {advice[level]}"
        print(plan)
        answer = ask("Keep this plan? Say 'yes', 'more practice', 'more review' or 'stop'.").lower()
        step = max(1, round(minutes / 10))
        if answer == "yes":
            return plan
        if answer == "more practice":
            practice = min(minutes - 1, practice + step)
        elif answer == "more review":
            practice = max(1, practice - step)
        elif answer == "stop":
            return ""
        else:
            print("Tell me which part you'd like to change.")


def turing_demo(level):
    print("Judge, look away while the volunteer types.")
    # Scroll the volunteer's answer out of view before the judge reads the replies.
    human = ask("Volunteer, in your own words: What is AI?", reply_gap=26)
    answers = [("volunteer", human), ("chatbot", ANSWERS["ai"][level])]
    random.shuffle(answers)
    print("Judge, both answers are to the question 'What is AI?'")
    print("A.", answers[0][1])
    print("B.", answers[1][1])
    choice = ask("Which answer did the volunteer write, A or B?").upper()
    while choice not in ("A", "B"):
        choice = ask("Please enter A or B.").upper()
    human_label = "A" if answers[0][0] == "volunteer" else "B"
    print("Correct!" if choice == human_label else "That was my answer.")
    print(f"The volunteer wrote {human_label}.")


def main():
    print("---- Hi! I'm a rule-based chatbot. We can talk about AI or try a short activity.")
    name = ask("What is your first name?")
    age = ask(f"Nice to meet you, {name}. How old are you?")
    while not age.isdecimal() or not 1 <= int(age) <= 120:
        age = ask("Please enter your age in whole years, from 1 to 120.")
    level = ask("Choose your AI level: 1 beginner, 2 intermediate or 3 advanced.")
    while level not in ("1", "2", "3"):
        level = ask("Please enter 1, 2 or 3.")
    level = int(level) - 1
    first_example = 0 if int(age) < 18 else 1
    job, saved_plan, last_topic = "", "", ""
    last_example = first_example
    print(MENU)
    while True:
        raw = ask("What would you like to ask?")
        text = clean_message(raw)
        words = set(text.split())
        feelings = re.sub(r"\b(?:not|never) (?:very |really )?\w+", "", text).split()
        if "worried" in feelings:
            print("I can see why that might be on your mind.")
        elif "confused" in feelings:
            print("Let's start with one idea and work from there.")
        elif "excited" in feelings:
            print("I'm glad this caught your interest!")

        # Read the original job title so spell-checking cannot change it.
        match = re.match(r"(?:i'm an? |i am an? |i work as an? |my job is (?:an? )?)(.+)",
                         raw.lower().replace("’", "'"))
        if match:
            job = match.group(1).split(" and ")[0].strip(" .!?")
            print(f"I'll remember that you work as a {job}.")
        elif text in ("my profile", "what is my job", "what's my job", "do you remember my job"):
            print(f"Your name is {name}.", f"You work as a {job}." if job else "You haven't told me your job yet.")
        elif text == "my plan":
            print(saved_plan or "There is no plan created yet. Just type 'plan' and we will make one.")
        elif text in ("menu", "help"):
            print(MENU)
        elif "turing" in words and "demo" in words:
            turing_demo(level)
        elif "turing" in words:
            print("In a Turing Test, a judge uses conversation to decide who is human. Type 'turing demo' to try it.")
        elif "game" in words or text in ("play", "let's play"):
            number_game()
        elif "plan" in words:
            saved_plan = study_plan(level) or saved_plan
        elif text in ("hi", "hello", "hey"):
            print(random.choice([f"Hi, {name}!", f"Hello, {name}!"]))
        else:
            topic = ""
            for subject, keywords in KEYWORDS.items():
                if words & keywords:
                    topic = subject
                    break
            wants_example = bool(words & {"example", "examples", "another"})
            if wants_example and not topic:
                topic = last_topic
            if not topic:
                if {"worried", "confused", "excited"}.intersection(feelings):
                    print("Which part of AI is on your mind?")
                else:
                    print("Could you rephrase that? Type 'menu' for ideas or 'bye' to finish.")
                continue
            index = first_example
            if wants_example and topic == last_topic:
                index = 1 - last_example
            if not wants_example:
                print(ANSWERS[topic][level])
                if topic == "jobs" and job:
                    print(f"In your work as a {job}, think about which tasks you could safely delegate to AI.")
            print(EXAMPLES[topic][index])
            last_topic, last_example = topic, index


if __name__ == "__main__":
    main()

