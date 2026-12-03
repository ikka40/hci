"""
Human-Computer Interaction Assignment
Title: Effect of Colour Coding on User Accuracy

This program compares accuracy for the same type of task under two conditions:
1. Without colour coding
2. With colour coding

For each participant, enter the number of tasks attempted and the number answered
correctly in each condition. The program calculates overall accuracy percentages
and reports whether colour coding improved accuracy.
"""

def get_integer(prompt, minimum=0):
    """Read a valid integer from the user."""
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Please enter a number greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def get_correct_count(prompt, tasks_attempted):
    """Read a correct-answer count that does not exceed the task count."""
    while True:
        correct = get_integer(prompt)
        if correct <= tasks_attempted:
            return correct
        print("Correct answers cannot be greater than tasks attempted.")


def accuracy_percentage(correct, attempted):
    """Return accuracy as a percentage, or zero if no tasks were attempted."""
    if attempted == 0:
        return 0.0
    return (correct / attempted) * 100


def main():
    print("=" * 58)
    print("HCI EXPERIMENT: EFFECT OF COLOUR CODING ON ACCURACY")
    print("=" * 58)
    print("Compare performance on the same type of task with and without colour.")
    print()

    participants = get_integer("Enter the number of participants: ", minimum=1)

    without_tasks_total = 0
    without_correct_total = 0
    with_tasks_total = 0
    with_correct_total = 0

    for participant in range(1, participants + 1):
        print(f"\n--- Participant {participant} ---")

        print("Condition A: WITHOUT colour coding")
        tasks_without = get_integer("Number of tasks attempted: ")
        correct_without = get_correct_count(
            "Number of tasks answered correctly: ", tasks_without
        )

        print("Condition B: WITH colour coding")
        tasks_with = get_integer("Number of tasks attempted: ")
        correct_with = get_correct_count(
            "Number of tasks answered correctly: ", tasks_with
        )

        without_tasks_total += tasks_without
        without_correct_total += correct_without
        with_tasks_total += tasks_with
        with_correct_total += correct_with

    accuracy_without = accuracy_percentage(
        without_correct_total, without_tasks_total
    )
    accuracy_with = accuracy_percentage(with_correct_total, with_tasks_total)
    difference = accuracy_with - accuracy_without

    print("\n" + "=" * 58)
    print("EXPERIMENT RESULTS")
    print("=" * 58)
    print(
        f"{'Condition':<28}{'Correct / Attempted':<20}{'Accuracy':>10}"
    )
    print("-" * 58)
    print(
        f"{'Without colour coding':<28}"
        f"{without_correct_total} / {without_tasks_total:<16}"
        f"{accuracy_without:>9.2f}%"
    )
    print(
        f"{'With colour coding':<28}"
        f"{with_correct_total} / {with_tasks_total:<16}"
        f"{accuracy_with:>9.2f}%"
    )
    print("-" * 58)
    print(f"Accuracy difference: {difference:+.2f} percentage points")

    if difference > 0:
        print("Conclusion: Accuracy was higher with colour coding.")
    elif difference < 0:
        print("Conclusion: Accuracy was lower with colour coding.")
    else:
        print("Conclusion: Accuracy was the same in both conditions.")

if __name__ == "__main__":
    main()
