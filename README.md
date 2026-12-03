# Scholarship Shortlist with Merge Sort

CISC 121 Project, Fall 2026. Austin Chen.

Live app (Render): https://cisc121-merge-sort-scholarship.onrender.com

The Render app may take up to a minute to wake up on first load.

## Chosen Problem

Scholarship Shortlist (Problem Idea 3). A scholarship committee has a list of applicants. Each applicant has a name, a GPA, volunteer hours and an essay score. My app gives each applicant one final score out of 100, sorts the applicants from highest to lowest score with merge sort, and shows the top N applicants and the full ranking.

How the final score works:

| Part | Points | Formula |
|---|---|---|
| GPA | 50 | GPA / 4.3 x 50 |
| Essay | 30 | essay score / 100 x 30 |
| Volunteer hours | 20 | hours / 100 x 20 (hours stop counting after 100) |

GPA is worth the most because the scholarship is academic. Volunteer hours stop counting after 100 so one very large number cannot outweigh everything else.

## Chosen Algorithm: Merge Sort

Why merge sort fits this problem:

- It is stable. If two applicants have the same final score, the one who applied first stays ahead. This is a fair tie-breaker and it needs no extra code. Quick sort is not stable.
- It always takes about n log n steps, no matter what order the applicants are in. Quick sort can get slow (n squared) when the list is already sorted.
- It is easy to show. "Split in half, sort each half, merge" is easy to draw as boxes.

Preconditions and assumptions:

- Merge sort does not need the list to be in any order first.
- Every applicant needs a number to sort by (the final score). The app checks every line before sorting: GPA must be 0 to 4.3, essay score 0 to 100, volunteer hours 0 to 5000, and every line needs a name and exactly 4 values. If something is wrong, the app lists each problem with its line number and does not sort.
- The app accepts 1 to 20 applicants so the steps stay easy to follow.
- The sort is written by hand in the functions merge_sort and merge in app.py. They do not use sorted(), list.sort(), "in", or any library function that sorts. sorted() is only used in test_app.py to check my answers.

Data types:

- Each applicant is a dictionary: name (string), gpa, hours, essay, score (numbers) and order (the order the application was received).
- The applicants are stored in a list of dictionaries.
- Each step of the sort is saved in a list as [message, picture].

What the user sees during the simulation:

| Colour | Meaning |
|---|---|
| Blue | Applicants in the left half |
| Orange | Applicants in the right half |
| Yellow | The two applicants being compared right now |
| Grey | Applicants already moved into the merged list |
| Green | The merged (sorted) list |

Each step also has a sentence that explains it, for example "Compare Maya Chen (76.62) with Sofia Rossi (74.93). Maya Chen goes next." The user can press Next, Previous, or Play (one step per second) and Pause.

## Demo

![Merge sort running step by step](screenshots/demo.gif)

Comparing the first applicant in each half (yellow):

![Merge step](screenshots/2_merge_step.png)

Final ranking:

![Final ranking](screenshots/3_final_ranking.png)

Shortlist and full ranking:

![Results](screenshots/4_results.png)

Input checking:

![Input errors](screenshots/5_input_errors.png)

Full app: [screenshots/1_app.png](screenshots/1_app.png)

## Problem Breakdown & Computational Thinking

### Flowchart

![Flowchart](flowchart.png)

### Decomposition

1. Read the applicants from the text box and check each line.
2. Work out the final score for each applicant.
3. Merge sort: split the list in half, sort each half (recursion), then merge the two sorted halves.
4. Save each split, comparison and merge as a step.
5. Show the steps one at a time.
6. Show the top N applicants and the full ranking.

### Pattern Recognition

- Merge sort does the same three things at every level: split, sort each half, merge.
- Inside every merge, the same comparison repeats: look at the first applicant left in each half, move the one with the higher score into the merged list, and move forward in that half.
- When one half runs out, the rest of the other half is copied over because it is already in order.

### Abstraction

- Shown to the user: the left half, the right half, the merged list, which two applicants are being compared, and a sentence explaining each step.
- Hidden from the user: list indexes, the recursive calls, copies of lists, and the score arithmetic (the formula is written once at the top of the app instead).

### Algorithm Design (input, process, output)

- Input: a text box with one applicant per line (name, GPA, volunteer hours, essay score) and a number box for Top N. The user can also load sample data or make random applicants.
- Process: check the input, work out the final scores, run merge sort and save each step.
- Output: a picture of each step with an explanation, a shortlist of the top N applicants, the number of comparisons, an explanation of any ties, and a full ranking table.

## Steps to Run

Run it on your own computer:

```
pip install -r requirements.txt
python app.py
```

Then open http://localhost:7860 in a browser.

requirements.txt:

```
gradio==6.33.0
```

Run the tests:

```
python test_app.py
```

## Live App Link

Render: https://cisc121-merge-sort-scholarship.onrender.com

The Render app may take up to a minute to wake up on first load.

The course update on December 2 said to use Render instead of Hugging Face, so this link replaces the Hugging Face link. The app reads Render's PORT setting and listens on 0.0.0.0, as the update describes.

## Testing

### Automated tests (test_app.py)

| What was tested | Expected | Actual |
|---|---|---|
| Empty list, one item, two items | Same order as sorted(..., reverse=True) | Pass |
| Already sorted list, reverse order list | Same order as sorted | Pass |
| All scores the same, decimals and duplicates | Same order as sorted | Pass |
| 200 random lists of 0 to 20 scores | Same order as sorted every time | Pass |
| Ties: scores 80, 90, 80, 70, 90 | Tied applicants keep their original order | Pass |
| Final score | 100 for perfect marks, 0 for zeros, hours over 100 add nothing | Pass |
| Good input with a blank line | 2 applicants, no errors | Pass |
| Missing value, GPA "abc", GPA 5.0, hours -4, essay 101, no name, empty box | One clear error each | Pass |
| 21 applicants | Error: at most 20 | Pass |
| Top N of 0, 2.5 or blank | Error | Pass |
| Top N of 50 with 8 applicants | Shows all 8 | Pass |

### Manual tests in the app

| What was tried | Expected | Actual |
|---|---|---|
| Sample data, Top N = 3 | Ethan Brooks 84.1, Aiden Patel 79.71, Maya Chen 76.62. 15 comparisons, 31 steps. Tie between Liam O'Brien and Sofia Rossi explained | As expected |
| GPA 5.2, hours "abc", a line with 3 values, Top N = 0 | Four error messages with line numbers, nothing sorted | As expected (see screenshot above) |
| Only one applicant | Ranked with 0 comparisons (base case) | As expected |
| Make random applicants (8), then Rank | A new list is ranked correctly | As expected |
| Play, then Pause, then Previous | Steps move every second, stop on Pause, go back one step | As expected |

## Author & AI Acknowledgment

Author: Austin Chen

AI use: The project guidelines allow AI up to Level 4. I used Claude (Anthropic), an AI assistant, to generate the code, the tests, the flowchart and a first draft of this README.

Sources:

- CISC 121 lecture notes on merge sort and computational thinking
- VisuAlgo sorting visualizations: https://visualgo.net/en/sorting
- Gradio documentation: https://www.gradio.app/docs
- Render documentation: https://render.com/docs/web-services
