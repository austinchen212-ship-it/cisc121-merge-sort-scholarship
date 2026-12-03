# Tests for app.py
# Run with:  python test_app.py
# sorted() is only used here, to check that my merge sort gives the right answer.

import random

from app import merge_sort, read_applicants, read_top_n, final_score


def make_people(scores):
    """Make simple applicants from a list of scores."""
    people = []
    for k in range(len(scores)):
        people.append({"name": "P" + str(k), "score": scores[k], "order": k})
    return people


def get_scores(people):
    scores = []
    for person in people:
        scores.append(person["score"])
    return scores


def test_edge_cases():
    cases = [
        [],                      # empty list
        [42],                    # one item
        [1, 2],                  # two items in the wrong order
        [5, 4, 3, 2, 1],         # already sorted (highest first)
        [1, 2, 3, 4, 5, 6, 7],   # reverse order, odd length
        [7, 7, 7, 7],            # all the same
        [3.5, 0, 99.9, 3.5, 2],  # decimals and duplicates
    ]
    for scores in cases:
        result = merge_sort(make_people(scores), [])
        assert get_scores(result) == sorted(scores, reverse=True)


def test_random_lists():
    for trial in range(200):
        size = random.randint(0, 20)
        scores = []
        for k in range(size):
            scores.append(random.randint(0, 100))
        result = merge_sort(make_people(scores), [])
        assert get_scores(result) == sorted(scores, reverse=True)


def test_ties_keep_original_order():
    people = make_people([80, 90, 80, 70, 90])
    result = merge_sort(people, [])
    orders = []
    for person in result:
        orders.append(person["order"])
    assert orders == [1, 4, 0, 2, 3]


def test_steps_are_saved():
    steps = []
    merge_sort(make_people([4, 9, 1, 7]), steps)
    assert len(steps) > 0


def test_final_score():
    assert final_score(4.3, 100, 100) == 100
    assert final_score(0, 0, 0) == 0
    assert final_score(4.3, 500, 100) == 100  # hours over 100 do not count


def test_good_input():
    applicants, errors = read_applicants("Ana, 3.5, 20, 80\n\nBo, 4.0, 5, 70")
    assert errors == []
    assert len(applicants) == 2


def test_bad_input():
    bad_lines = [
        "Ana, 3.5, 20",          # missing a value
        "Ana, abc, 20, 80",      # GPA is not a number
        "Ana, 5.0, 20, 80",      # GPA too high
        "Ana, 3.5, -4, 80",      # negative hours
        "Ana, 3.5, 20, 101",     # essay too high
        ", 3.5, 20, 80",         # no name
        "",                      # nothing entered
    ]
    for line in bad_lines:
        applicants, errors = read_applicants(line)
        assert len(errors) == 1


def test_too_many_applicants():
    text = ""
    for k in range(21):
        text = text + "P" + str(k) + ", 3.0, 10, 80\n"
    applicants, errors = read_applicants(text)
    assert len(errors) == 1


def test_top_n():
    assert read_top_n(3, 8) == (3, "")
    assert read_top_n(50, 8) == (8, "")   # more than the number of applicants
    assert read_top_n(0, 8)[1] != ""
    assert read_top_n(2.5, 8)[1] != ""
    assert read_top_n(None, 8)[1] != ""


if __name__ == "__main__":
    tests = [test_edge_cases, test_random_lists, test_ties_keep_original_order, test_steps_are_saved,
             test_final_score, test_good_input, test_bad_input, test_too_many_applicants, test_top_n]
    for test in tests:
        test()
        print("Passed:", test.__name__)
    print("All tests passed.")
