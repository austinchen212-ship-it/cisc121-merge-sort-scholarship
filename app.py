# CISC 121 Project: Scholarship Shortlist
# Ranks scholarship applicants with merge sort and shows every step.
# Author: Austin Chen

import os
import random

import gradio as gr

MAX_APPLICANTS = 20

SAMPLE_DATA = """Maya Chen, 3.70, 45, 82
Liam O'Brien, 3.95, 10, 90
Aiden Patel, 3.20, 120, 75
Sofia Rossi, 3.95, 10, 90
Noah Williams, 2.85, 60, 95
Zara Ahmed, 4.10, 30, 70
Ethan Brooks, 3.50, 85, 88
Chloe Martin, 4.30, 0, 60"""

NAMES = ["Aisha", "Ben", "Chloe", "Daniel", "Emma", "Farah", "Gabriel", "Hana",
         "Isaac", "Jasmine", "Kai", "Leah", "Mateo", "Nadia", "Omar", "Priya",
         "Quinn", "Rosa", "Sam", "Tariq", "Uma", "Victor", "Wen", "Zoe"]


# ---------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------

def final_score(gpa, hours, essay):
    """Final score out of 100.
    GPA is worth 50 points, the essay 30 points, and volunteer hours 20 points.
    Volunteer hours stop counting after 100 hours."""
    if hours > 100:
        hours = 100
    score = (gpa / 4.3) * 50 + (essay / 100) * 30 + (hours / 100) * 20
    return round(score, 2)


# ---------------------------------------------------------------
# Reading and checking the input
# ---------------------------------------------------------------

def read_applicants(text):
    """Turn the text box into a list of applicants.
    Each line should be: name, GPA, volunteer hours, essay score
    Returns two lists: the applicants, and any error messages."""
    applicants = []
    errors = []
    lines = text.split("\n")

    line_number = 0
    for line in lines:
        line_number = line_number + 1
        if line.strip() == "":
            continue  # skip empty lines

        parts = line.split(",")
        if len(parts) != 4:
            errors.append("Line " + str(line_number) + ": needs 4 values separated by commas "
                          "(name, GPA, volunteer hours, essay score).")
            continue

        name = parts[0].strip()
        try:
            gpa = float(parts[1])
            hours = float(parts[2])
            essay = float(parts[3])
        except ValueError:
            errors.append("Line " + str(line_number) + ": GPA, volunteer hours and essay score must be numbers.")
            continue

        if name == "":
            errors.append("Line " + str(line_number) + ": the name is missing.")
        elif not (0 <= gpa <= 4.3):
            errors.append("Line " + str(line_number) + ": GPA must be between 0 and 4.3.")
        elif not (0 <= hours <= 5000):
            errors.append("Line " + str(line_number) + ": volunteer hours must be between 0 and 5000.")
        elif not (0 <= essay <= 100):
            errors.append("Line " + str(line_number) + ": essay score must be between 0 and 100.")
        else:
            applicant = {
                "name": name,
                "gpa": gpa,
                "hours": hours,
                "essay": essay,
                "score": final_score(gpa, hours, essay),
                "order": len(applicants) + 1,  # the order the application was received
            }
            applicants.append(applicant)

    if len(applicants) == 0 and len(errors) == 0:
        errors.append("Please enter at least one applicant.")
    if len(applicants) > MAX_APPLICANTS:
        errors.append("Please enter at most " + str(MAX_APPLICANTS) + " applicants so the steps are easy to follow.")
    return applicants, errors


def read_top_n(value, count):
    """Check the Top N box. Returns (top_n, error message)."""
    if value is None or value < 1 or value != int(value):
        return 0, "Top N must be a whole number of 1 or more."
    top_n = int(value)
    if top_n > count:
        top_n = count  # can't show more applicants than there are
    return top_n, ""


# ---------------------------------------------------------------
# Merge sort (highest score first)
# ---------------------------------------------------------------

def merge_sort(applicants, steps):
    """Sort applicants from highest to lowest score using merge sort.
    Each split, comparison and merge is saved in steps so the app can show it."""
    # Base case: a list with 0 or 1 applicants is already sorted
    if len(applicants) <= 1:
        return applicants

    # Divide: split the list into two halves
    middle = len(applicants) // 2
    left = applicants[:middle]
    right = applicants[middle:]
    add_step(steps, "Split this group into a left half and a right half.", left, right, [], -1, -1)

    # Conquer: sort each half with merge sort (recursion)
    left = merge_sort(left, steps)
    right = merge_sort(right, steps)

    # Combine: merge the two sorted halves into one sorted list
    return merge(left, right, steps)


def merge(left, right, steps):
    """Merge two sorted lists (highest score first) into one sorted list."""
    merged = []
    i = 0  # position in left
    j = 0  # position in right

    # Compare the front of each half and move the higher score into merged
    while i < len(left) and j < len(right):
        a = left[i]
        b = right[j]
        if a["score"] >= b["score"]:
            # ">=" means a tie goes to the left side, so tied applicants keep their original order
            message = ("Compare " + a["name"] + " (" + str(a["score"]) + ") with " + b["name"] +
                       " (" + str(b["score"]) + "). " + a["name"] + " goes next.")
            add_step(steps, message, left, right, merged, i, j)
            merged.append(a)
            i = i + 1
        else:
            message = ("Compare " + a["name"] + " (" + str(a["score"]) + ") with " + b["name"] +
                       " (" + str(b["score"]) + "). " + b["name"] + " goes next.")
            add_step(steps, message, left, right, merged, i, j)
            merged.append(b)
            j = j + 1

    # One half is empty now, so copy the rest of the other half (it is already in order)
    while i < len(left):
        merged.append(left[i])
        i = i + 1
    while j < len(right):
        merged.append(right[j])
        j = j + 1

    add_step(steps, "The two halves are now merged into one sorted group.", left, right, merged, i, j)
    return merged


# ---------------------------------------------------------------
# Drawing the steps
# ---------------------------------------------------------------

def draw_box(applicant, color):
    """One applicant as a small box with their name and score."""
    return ("<div style='display:inline-block; margin:3px; padding:6px 10px; border:1px solid black; "
            "background:" + color + "; color:black; font-family:Arial; font-size:13px;'>"
            + applicant["name"] + "<br>" + str(applicant["score"]) + "</div>")


def draw_row(label, group, current, color):
    """A labelled row of boxes.
    The box at position current is yellow (being compared).
    Boxes before current are grey (already moved into the merged list)."""
    row = ("<div style='margin:4px 0;'><span style='display:inline-block; width:110px; "
           "color:black; font-family:Arial; font-size:13px;'>" + label + "</span>")
    if len(group) == 0:
        row = row + "<span style='color:gray; font-family:Arial; font-size:13px;'>(empty)</span>"
    for k in range(len(group)):
        if k == current:
            box_color = "yellow"
        elif k < current:
            box_color = "lightgray"
        else:
            box_color = color
        row = row + draw_box(group[k], box_color)
    return row + "</div>"


def add_step(steps, message, left, right, merged, i, j):
    """Save one step: a message and a picture of the left half, right half and merged list."""
    picture = draw_row("Left half", left, i, "lightblue")
    picture = picture + draw_row("Right half", right, j, "navajowhite")
    picture = picture + draw_row("Merged so far", merged, -1, "lightgreen")
    steps.append([message, wrap(picture)])


def wrap(picture):
    """White background so the picture is readable in light and dark mode."""
    return "<div style='background:white; padding:10px; border:1px solid black;'>" + picture + "</div>"


# ---------------------------------------------------------------
# Gradio functions
# ---------------------------------------------------------------

def show_step(steps, index):
    """Return the picture, the message and the index for one step."""
    if len(steps) == 0:
        return "", "", 0
    if index < 0:
        index = 0
    if index > len(steps) - 1:
        index = len(steps) - 1
    message = "Step " + str(index + 1) + " of " + str(len(steps)) + ": " + steps[index][0]
    return steps[index][1], message, index


def next_step(steps, index):
    return show_step(steps, index + 1)


def previous_step(steps, index):
    return show_step(steps, index - 1)


def start_playing():
    return gr.Timer(active=True)


def stop_playing():
    return gr.Timer(active=False)


def make_summary(ranked, top_n, comparisons):
    """Explain the result in plain words."""
    text = "Shortlist (top " + str(top_n) + "):\n"
    for k in range(top_n):
        text = text + str(k + 1) + ". " + ranked[k]["name"] + " (final score " + str(ranked[k]["score"]) + ")\n"

    text = text + "\nMerge sort made " + str(comparisons) + " comparison(s) to rank " + str(len(ranked)) + " applicant(s).\n"

    # Explain ties, because merge sort keeps tied applicants in the order they applied
    for k in range(len(ranked) - 1):
        a = ranked[k]
        b = ranked[k + 1]
        if a["score"] == b["score"]:
            text = (text + "\nTie: " + a["name"] + " and " + b["name"] + " both scored " + str(a["score"]) + ". "
                    + a["name"] + " is listed first because they applied first. Merge sort keeps ties in their original order.\n")
    return text


def rank(text, top_n_value):
    """Main button: check the input, run merge sort, and fill in every output."""
    applicants, errors = read_applicants(text)
    top_n, top_n_error = read_top_n(top_n_value, len(applicants))
    if top_n_error != "":
        errors.append(top_n_error)

    if len(errors) > 0:
        status = "Please fix these problems, then press Rank applicants again:\n"
        for error in errors:
            status = status + "- " + error + "\n"
        return status, [], 0, "", "", "", []

    steps = []
    steps.append(["Starting list, in the order the applications were received.",
                  wrap(draw_row("Applicants", applicants, -1, "white"))])
    ranked = merge_sort(applicants, steps)
    steps.append(["Done. This is the final ranking, highest score first.",
                  wrap(draw_row("Final ranking", ranked, -1, "lightgreen"))])

    # Count the comparison steps
    comparisons = 0
    for step in steps:
        if step[0].startswith("Compare"):
            comparisons = comparisons + 1

    table = []
    for k in range(len(ranked)):
        a = ranked[k]
        table.append([k + 1, a["name"], a["gpa"], a["hours"], a["essay"], a["score"]])

    status = "Ranked " + str(len(ranked)) + " applicant(s). Use Next, Previous or Play to see each step."
    picture, message, index = show_step(steps, 0)
    return status, steps, index, picture, message, make_summary(ranked, top_n, comparisons), table


def make_random_applicants(count):
    """Make random applicants so the app is not tied to one dataset."""
    names = random.sample(NAMES, int(count))
    lines = []
    for name in names:
        gpa = round(random.uniform(2.0, 4.3), 2)
        hours = random.randint(0, 150)
        essay = random.randint(50, 100)
        lines.append(name + ", " + str(gpa) + ", " + str(hours) + ", " + str(essay))
    return "\n".join(lines)


def load_sample():
    return SAMPLE_DATA


# ---------------------------------------------------------------
# User interface
# ---------------------------------------------------------------

INTRO = """
# Scholarship Shortlist with Merge Sort

A scholarship committee needs to rank applicants. This app gives each applicant a final score
out of 100, then sorts them from highest to lowest score using merge sort. You can watch every
step of the sort.

Final score = GPA / 4.3 x 50 + essay / 100 x 30 + volunteer hours / 100 x 20
(volunteer hours stop counting after 100).

How to use it:
1. Type one applicant per line as: name, GPA (0 to 4.3), volunteer hours, essay score (0 to 100).
   Or press Load sample data or Make random applicants.
2. Choose Top N and press Rank applicants.
3. Use Next, Previous or Play to watch merge sort.
"""

COLOURS = """
Colours: blue = left half, orange = right half, yellow = the two applicants being compared,
grey = already moved into the merged list, green = merged (sorted) list.
"""

with gr.Blocks(title="Scholarship Shortlist") as demo:
    gr.Markdown(INTRO)

    applicants_box = gr.Textbox(value=SAMPLE_DATA, lines=10,
                                label="Applicants (one per line: name, GPA, volunteer hours, essay score)")
    with gr.Row():
        sample_button = gr.Button("Load sample data")
        random_count = gr.Slider(2, MAX_APPLICANTS, value=8, step=1, label="Number of random applicants")
        random_button = gr.Button("Make random applicants")
    top_n_box = gr.Number(value=3, label="Top N (how many applicants to shortlist)")
    rank_button = gr.Button("Rank applicants", variant="primary")
    status_box = gr.Textbox(label="Status", lines=2)

    gr.Markdown("## Merge sort, step by step")
    gr.Markdown(COLOURS)
    picture_box = gr.HTML()
    step_box = gr.Textbox(label="What is happening")
    with gr.Row():
        previous_button = gr.Button("Previous")
        play_button = gr.Button("Play")
        pause_button = gr.Button("Pause")
        next_button = gr.Button("Next")

    gr.Markdown("## Results")
    summary_box = gr.Textbox(label="Shortlist", lines=8)
    ranking_table = gr.Dataframe(headers=["Rank", "Name", "GPA", "Volunteer hours", "Essay", "Final score"],
                                 label="Full ranking", interactive=False)

    steps_state = gr.State([])   # list of [message, picture]
    index_state = gr.State(0)    # which step is showing
    timer = gr.Timer(1.0, active=False)  # used by Play: moves to the next step every second

    rank_outputs = [status_box, steps_state, index_state, picture_box, step_box, summary_box, ranking_table]
    step_outputs = [picture_box, step_box, index_state]

    sample_button.click(load_sample, None, applicants_box)
    random_button.click(make_random_applicants, random_count, applicants_box)
    rank_button.click(rank, [applicants_box, top_n_box], rank_outputs)
    demo.load(rank, [applicants_box, top_n_box], rank_outputs)  # show the sample when the page opens

    next_button.click(next_step, [steps_state, index_state], step_outputs)
    previous_button.click(previous_step, [steps_state, index_state], step_outputs)
    play_button.click(start_playing, None, timer)
    pause_button.click(stop_playing, None, timer)
    timer.tick(next_step, [steps_state, index_state], step_outputs)


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860))
    )
