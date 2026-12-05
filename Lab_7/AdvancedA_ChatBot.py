import random
import re
from getpass import getpass
from shutil import get_terminal_size
from textwrap import fill


LEVELS = ["beginner", "intermediate", "advanced"]
YES = {"yes", "y", "sure", "ok", "okay"}
NO = {"no", "n", "no thanks"}
BACK = {"stop", "back", "cancel"}
EXIT = {"quit", "exit", "bye", "goodbye"}
MENU = ("You can ask me how AI works, what an agent does, how AI might affect your job, or what risks it brings. "
        "If you'd like to try something, type 'game', 'plan' or 'turing demo'.")
HELP = """You can ask a question in your own words, like 'Will AI take my job?'
  'another example' gives you a different example of the topic we're discussing.
  You can tell me your job, e.g. "I'm a doctor", so I can give you a relevant example.
  'my profile' shows what I remember about you. 'my plan' brings back the plan we agreed on.
  'game' starts a number game. You pick the number and I try to guess it.
  'plan' helps you decide how much study time to spend on review and practice.
  'turing' explains the Turing Test. 'turing demo' lets you try it with a friend.
  'menu' lists the topics, and 'help' brings back these instructions.
  During an activity, type 'stop' to return to our chat. Type 'bye' to finish chatting."""
BACK_HINT = "Type 'stop' to return to our chat."
FOLLOW_UP = "Can I help with anything else? Type 'bye' when you're ready to finish."

# Each topic has one explanation per experience level.
LESSONS = {
    "ai": ["AI is short for artificial intelligence. One way to build it is to show a computer examples so it can recognise something new.",
           "AI includes systems that follow rules and systems that learn from examples. With machine learning, the examples help a model decide what to do with a new input.",
           "AI covers several approaches, including search and machine learning. In supervised learning, you train a model on labelled examples and test how well it generalises to unseen cases."],
    "agents": ["An intelligent agent picks up clues about what's happening around it and uses them to decide what to do next.",
               "An agent has a goal. It observes its surroundings, takes an action and uses the next observation to see what changed.",
               "An agent chooses actions according to a policy. Its actions can change the environment, so each new observation can affect its next decision."],
    "jobs": ["It depends on what you do in a typical day. AI might handle one task while you still make the decisions that follow.",
             "Tasks within the same job can be quite different. AI is often a better fit for the repetitive parts than for the ones that need judgment.",
             "I'd look at the cost of an error in each task. A tool that suggests a first draft can be useful even when the final decision needs expert review."],
    "takeover": ["I wouldn't assume AI will take over the world. Being good at a task doesn't automatically give a program control over anything else.",
                 "An AI takeover isn't inevitable. What matters is which decisions people hand over to AI and whether they can still step in.",
                 "I wouldn't call an AI takeover inevitable. A real concern is giving AI control over important systems without a reliable way for people to intervene."],
    "risks": ["Nobody knows exactly what future AI will do. One risk we can see today is how easy it is to trust a confident answer that's actually wrong.",
              "It's hard to predict how much control people will give AI. A useful question today is who checks its decisions and what happens when it makes a mistake.",
              "A system's impact depends partly on what it's allowed to decide. Even a model with high overall accuracy can make costly mistakes for a particular group."]
}
# School examples for younger users, workplace examples for adults.
EXAMPLES = {
    "ai": ("Think of a maths app that reads your handwriting. After seeing lots of handwritten digits, it can recognise a 7 even if yours looks different from your teacher's.",
           "Take the spam filter in your inbox. Messages marked as spam give it examples of what to look for when a new email arrives."),
    "agents": ("Picture a small robot in a maze. When its sensor detects a wall, it turns and checks whether the new path is clear.",
               "Think of a warehouse robot carrying a parcel. If a trolley blocks the aisle, the robot can look for another route to the same shelf."),
    "jobs": ("On a school newspaper, AI could suggest a shorter headline. The editor still has to decide whether it tells the story fairly.",
             "In an office, AI could draft an invoice from an order. Someone who knows the customer would still need to check whether a promised discount was included."),
    "takeover": ("Think of a classroom robot. It can choose where to turn, and the teacher can still stop it with a switch.",
                 "For example, AI might suggest cancelling a train. If a rail operator has to approve the change, the AI can't cancel the service on its own."),
    "risks": ("Imagine asking a homework app when an event happened. If it gives the wrong year, checking the date in your textbook keeps the mistake out of your essay.",
              "Imagine a company using AI to shortlist applicants. Checking the people it passed over could reveal qualified candidates the system keeps missing.")
}
ROLES = {
    "doctor": "As a doctor, you could use AI to draft a visit summary. You would check it against what the patient said and correct any missing details before signing it.",
    "teacher": "As a teacher, you could use AI to draft a worksheet, then change the questions to match what your class found difficult yesterday.",
    "programmer": "As a programmer, you could ask AI to draft a unit test for a bug you found. You would check that the test fails before your fix and passes afterwards.",
    "technician": "Say a printer keeps jamming. AI might suggest checking the feed rollers, but you're the one who can open the printer and see where the paper actually catches.",
    "engineer": "If you're comparing two designs, AI can help you explore the options. You still have to check which one meets the requirements on site."
}
ROLE_ALIASES = {"software developer": "programmer", "software engineer": "programmer",
                "developer": "programmer", "coder": "programmer",
                "physician": "doctor", "medical doctor": "doctor"}
ROLE_NAMES = sorted(list(ROLES) + list(ROLE_ALIASES), key=len, reverse=True)
PRACTICE = {
    "programming": "write and test a function", "maths": "solve two problems",
    "physics": "draw a force diagram", "english": "write a short dialogue",
    "chemistry": "balance two equations", "biology": "draw a cell from memory",
    "literature": "explain a quotation", "history": "compare two sources",
    "geography": "read a contour map", "economics": "sketch a demand curve",
    "engineering": "calculate a load", "ai": "classify three examples by hand",
    "robotics": "trace a robot's next move", "databases": "write a JOIN query",
    "psychology": "explain an experiment"
}


LABEL_WIDTH = 11
new_bot_turn = True


def say(*parts):
    global new_bot_turn
    width = max(LABEL_WIDTH + 1, min(100, get_terminal_size().columns - 1))
    for line in " ".join(map(str, parts)).splitlines():
        label = "Chatbot:" if new_bot_turn else ""
        print(fill(line, width, initial_indent=label.ljust(LABEL_WIDTH),
                   subsequent_indent=" " * LABEL_WIDTH))
        new_bot_turn = False


def ask(question=None, hidden=False):
    global new_bot_turn
    if question:
        say(question)
    new_bot_turn = True
    print()
    prompt = "You:".ljust(LABEL_WIDTH)
    if hidden:
        answer = getpass(prompt)
    else:
        answer = input(prompt)
    print()
    return answer.strip()


def edit_distance(a, b):
    # Turning an empty string into the first j letters of b takes j insertions.
    previous_row = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        current_row = [i]
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cost = previous_row[j - 1]
            else:
                insert = current_row[j - 1] + 1
                delete = previous_row[j] + 1
                replace = previous_row[j - 1] + 1
                cost = min(insert, delete, replace)
            current_row.append(cost)
        previous_row = current_row
    return previous_row[-1]


def read_text(prompt=None):
    text = ask(prompt).lower().replace("’", "'")
    words = re.findall(r"[\w'+#-]+", text)
    vocabulary = "agents agent intelligence artificial worried confused practice review higher lower correct turing example".split()
    for i, word in enumerate(words):
        if len(word) < 4 or word in vocabulary:
            continue
        matches = []
        for candidate in vocabulary:
            if edit_distance(word, candidate) == 1:
                matches.append(candidate)
        if len(matches) == 1:
            words[i] = matches[0]
    text = " ".join(words)
    if text in EXIT:
        say("Goodbye!")
        raise SystemExit
    return text


def ask_activity(question, hidden=False):
    prompt = f"{question} {BACK_HINT}"
    if hidden:
        answer = ask(prompt, hidden=True)
    else:
        answer = read_text(prompt)
    if answer.lower() in BACK:
        say("Okay, we're back in the main chat.")
        return "stop"
    if answer.lower() in EXIT:
        say("Goodbye!")
        raise SystemExit
    return answer


def number_game():
    say("Pick a whole number from 1 to 31 and keep it to yourself. I'll try to guess it.")
    low, high = 1, 31
    while low <= high:
        guess = (low + high) // 2
        clue = ask_activity(f"Is it {guess}? Say 'higher' or 'lower' to point me in the right direction, or 'correct' if I've got it.")
        if clue == "correct" or clue in YES:
            say(random.choice([f"Got it! Your number was {guess}.", f"So it was {guess} all along. Thanks for playing!"]))
            return
        if clue in BACK:
            return
        if clue in {"higher", "too low"}:
            low = guess + 1
        elif clue in {"lower", "too high"}:
            high = guess - 1
        elif clue == "why":
            say(f"I'm looking between {low} and {high}. Starting in the middle lets me rule out about half the numbers with one clue.")
        else:
            say("Let's stick with the same guess for a moment.")
    say("We've run out of numbers that fit those clues. If you'd like another round, type 'game'.")


def practice_minutes(minutes):
    # Between 10 and 50 minutes a session belongs partly to both fuzzy sets.
    if minutes <= 10:
        long_session = 0
    elif minutes >= 50:
        long_session = 1
    else:
        long_session = (minutes - 10) / 40
    short_session = 1 - long_session
    practice_share = short_session * 0.4 + long_session * 0.8
    return round(minutes * practice_share)


def ask_study_minutes():
    estimates = {"very short": 5, "short": 15, "medium": 30, "long": 50, "very long": 90}
    while True:
        answer = ask_activity("How much time do you have to study? Give me a number of minutes, or say 'short', 'medium' or 'long'.")
        if answer in BACK:
            return
        if answer in estimates:
            minutes = estimates[answer]
            confirm = ask_activity(f"For a {answer} session, how about {minutes} minutes? Say 'yes' to use that or 'no' to pick another time.")
            if confirm in BACK:
                return
            if confirm in YES:
                return minutes
            if confirm in NO:
                say("Sure, let's find a time that suits you.")
                continue
        else:
            amount = re.fullmatch(r"(\d{1,3})\s*(?:minutes?|mins?)?", answer)
            if amount:
                minutes = int(amount.group(1))
                if 2 <= minutes <= 240:
                    return minutes
        say("I can plan a session anywhere from 2 to 240 minutes.")


def study_plan():
    minutes = ask_study_minutes()
    if minutes is None:
        return
    subject = ask_activity(f"Okay, we've got {minutes} minutes. Which subject would you like to work on?")
    while not any(c.isalpha() for c in subject):
        subject = ask_activity("What's the subject? Something like 'physics' or 'programming' will do.")
    if subject in BACK:
        return
    practice = practice_minutes(minutes)
    task = PRACTICE.get(subject, "try an exercise from your notes")
    while True:
        plan = f"For {subject}, spend {minutes - practice} min going over your notes. Then use the remaining {practice} min to {task}."
        say(plan)
        answer = ask_activity("Does that split work for you? Say 'yes' to keep it, or ask for 'more practice' or 'more review'.")
        if answer in YES or answer == "accept":
            say("Sounds good. I'll remember this plan while we chat. Type 'my plan' whenever you want to see it again.")
            return plan
        if answer in BACK:
            return
        step = max(1, round(minutes / 10))
        if answer in {"more practice", "less review", "practice"}:
            practice = min(minutes - 1, practice + step)
        elif answer in {"more review", "less practice", "review"}:
            practice = max(1, practice - step)
        elif answer == "why":
            say("For a short session I suggest about 40% practice. As you have more time, that share gradually rises to 80%. You can adjust it either way.")
        else:
            say("We can move a few minutes from one part to the other.")


def turing_demo():
    say("You'll need two people for this. One writes an answer and the other guesses which answer came from a person.")
    human = ask_activity("Volunteer, ask the judge to look away. In your own words, what is AI?", hidden=True)
    while not human:
        human = ask_activity("A sentence or two is enough. How would you explain AI to a friend?", hidden=True)
    if human in BACK:
        return
    bot_answer = random.choice(LESSONS["ai"])
    if random.randrange(2) == 0:
        first, second = human, bot_answer
        human_label = "a"
    else:
        first, second = bot_answer, human
        human_label = "b"
    say(f"Pass the screen to the judge. Here are the two answers to 'What is AI?'\nA. {first}\nB. {second}")
    choice = ask_activity("Judge, which one sounds like the volunteer's answer to you? Enter 'A' or 'B'.")
    while choice not in {"a", "b"} and choice not in BACK:
        choice = ask_activity("The answers are still in the same order. Which do you choose, 'A' or 'B'?")
    if choice in BACK:
        return
    if choice == human_label:
        result = "You got it!"
    else:
        result = "That was my answer."
    say(result, f"The volunteer wrote {human_label.upper()}.")


def occupation(text, prompted=False):
    """Recognise a stated occupation, or a job title given in reply to the bot."""
    sentence = re.split(r"\b(?:and|but|will|would|can|could|how|what|does)\b", text, maxsplit=1)[0].strip()
    if not sentence:
        return ""
    title = sentence
    stated_job = False
    has_intro = False
    intro = re.match(r"(i work as|my job is|my profession is|my occupation is|i am|i'm)\b", sentence)
    if intro:
        stated_job = intro.group() not in {"i am", "i'm"}
        rest = sentence[intro.end():]
        if rest and rest[0].isspace():
            has_intro = True
            title = rest.lstrip()
            title = re.sub(r"^an?\s+", "", title)

    for name in ROLE_NAMES:
        if title == name or (has_intro and title.startswith(name + " ")):
            return ROLE_ALIASES.get(name, name)
    if prompted or stated_job:
        for letter in title:
            if letter.isalpha():
                return title
    return ""


def contains_phrase(text, phrases):
    for phrase in phrases:
        if phrase in text:
            return True
    return False


def find_topic(words, text):
    takeover = contains_phrase(text, ("take over", "taking over", "takes over", "takeover"))
    about_control = takeover or words & {"rule", "control", "dominate"}
    if about_control and words & {"world", "humanity", "humans"}:
        return "takeover"
    if words & {"risk", "risks", "world", "danger", "bias"}:
        return "risks"
    job_words = {"job", "jobs", "career", "replace", "employment", "workplace", "profession", "occupation"}
    if words & job_words or contains_phrase(text, ("my work", "my role", "at work", "my field")):
        return "jobs"
    if takeover:
        return "takeover"
    if words & {"agent", "agents", "robot", "robots"}:
        return "agents"
    if words & {"ai", "intelligence", "learning"}:
        return "ai"
    return ""


def valid_name(name):
    for part in re.split("[-'’]", name):
        if not part.isalpha():
            return False
    return True


def respond_to_feeling(text):
    # Join a negation to the next word so "not very worried" does not trigger "worried".
    text = re.sub(r"\b(?:not|never|no longer) (?:really |very )?", "not_", text)
    feelings = set(text.split())
    if feelings & {"worried", "scared", "anxious", "afraid"}:
        say("I can see why that might be on your mind.")
    elif "confused" in feelings:
        say("Let's start with one idea and work from there.")
    elif "excited" in feelings:
        say("I'm glad this caught your interest!")
    else:
        return False
    return True


def main():
    say("Hi! I'm a rule-based chatbot developed by Roman Zhukovskiy. We can talk about AI or try a short activity together.")
    name = ask("Please enter your first name (one word). Type 'bye' to finish at any time.")
    while not valid_name(name):
        name = ask("Please enter only your first name (one word).")
    if name.lower() in EXIT:
        say("Goodbye!")
        return
    age = read_text(f"Nice to meet you, {name}. How old are you? That helps me choose examples.")
    while not re.fullmatch(r"[0-9]{1,3}", age) or not 1 <= int(age) <= 120:
        age = read_text("Could you give me your age in whole years, from 1 to 120?")
    age = int(age)
    level = read_text("How familiar are you with AI? Choose 1 if you're new to it, 2 if you know the basics, or 3 if you'd like the technical version.")
    while level not in {"1", "2", "3"}:
        level = read_text("Which fits you best? Enter 1 for beginner, 2 for intermediate or 3 for advanced.")
    level = int(level) - 1
    last_topic, last_example, role, saved_plan = "", "", "", ""
    say(MENU, "Type 'bye' whenever you're ready to finish.")

    while True:
        text = read_text()
        words = set(text.split())
        if text in NO:
            say(f"Bye, {name}!")
            break
        has_feeling = respond_to_feeling(text)
        stated_role = occupation(text)
        if stated_role:
            role = stated_role

        if text in {"what is my job", "what's my job", "what do i do for work", "what is my profession",
                    "do you remember my job", "do you remember my profession", "what is my occupation"}:
            say(f"You told me your job is {role}." if role else "You haven't told me your job yet.")
        elif text in {"help", "commands"}:
            say(HELP)
        elif text in {"menu", "what can you do", "what you can do"}:
            say(MENU)
        elif text in {"my profile", "what do you remember"}:
            say(f"You told me you're {age}, {name}, and you chose the {LEVELS[level]} level for our chat.")
            if role:
                say(f"When we talked about jobs, you mentioned '{role}'.")
            if last_topic:
                topic_names = {"ai": "AI basics", "jobs": "AI at work", "agents": "intelligent agents",
                               "risks": "AI risks", "takeover": "whether AI could take control"}
                say(f"We were talking about {topic_names[last_topic]}.")
        elif text == "my plan":
            say(saved_plan or "We haven't put a plan together yet. Type 'plan' and we can work one out.")
        elif "plan" in words and not words & {"job", "jobs"}:
            saved_plan = study_plan() or saved_plan
        elif words & {"game", "play", "guessing"}:
            number_game()
        elif "turing" in words and "demo" in words:
            turing_demo()
        elif "turing" in words or text in {"are you human", "who are you"}:
            say("I'm a chatbot that follows a set of rules. In a Turing Test, a judge uses conversation to decide who is human. If you have a friend with you, type 'turing demo' to try a short version.")
        else:
            topic = find_topic(words, text)
            if stated_role and (not topic or (topic == "ai" and "help me" in text)):
                topic = "jobs"
            wants_example = bool(words & {"example", "examples", "another"}) or "how are they used" in text
            if not topic and wants_example:
                topic = last_topic
            if topic:
                follow_up = topic == last_topic and wants_example
                last_topic = topic
                school, work = EXAMPLES[topic]
                if age < 18:
                    example, alternative = school, work
                else:
                    example, alternative = work, school
                if follow_up and example == last_example:
                    example = alternative
                if topic == "jobs" and not wants_example:
                    personal_job_phrases = ("my job", "my work", "my role", "my career", "my field", "my profession", "replace me")
                    if not role and contains_phrase(text, personal_job_phrases):
                        answer = ask_activity("It depends on the work. What job do you have in mind?")
                        if answer in BACK:
                            say(FOLLOW_UP)
                            continue
                        if answer and answer not in NO:
                            role = occupation(answer, prompted=True) or answer
                    example = ROLES.get(role, example)
                if not words & {"example", "examples", "another"}:
                    say(LESSONS[topic][level])
                say(example)
                last_example = example
            elif words & {"hi", "hello", "hey"}:
                say(random.choice([f"Hi, {name}! What's on your mind?", f"Hey, {name}! What would you like to explore?"]), "Type 'bye' to finish.")
                continue
            elif text == "how are you":
                say("Thanks for asking! I'm ready for a chat.")
            elif text in {"thanks", "thank you"}:
                say(random.choice(["You're welcome!", "Glad it helped!"]))
            elif has_feeling:
                say("Which part of AI are you thinking about? Type 'bye' to finish.")
                continue
            elif text in YES:
                say("Sure. What would you like to talk about? Type 'menu' for ideas or 'bye' to finish.")
                continue
            else:
                say("I didn't quite follow that. Could you put it another way? Type 'menu' for ideas or 'bye' to finish.")
                continue
        say(FOLLOW_UP)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
        say("Goodbye!")
