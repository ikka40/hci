"""
HCI Assignment: Interface Design Guidelines Search and Life-Cycle Classifier

Features
--------
1. Stores 20 interface design guidelines as records.
2. Each record contains guideline text, source book, category, and likely
   software life-cycle activity.
3. Lets the user search by keyword or source book.
4. Displays the life-cycle activity associated with each guideline.

Run with:
    python interface_guidelines.py
"""

from textwrap import fill

GUIDELINES = [
  {
    "guideline": "Keep users informed about system state through immediate, clear, and appropriate feedback after every action.",
    "source_book": "Usability Engineering",
    "category": "Visibility of system status",
    "activity": "Interface design and prototyping"
  },
  {
    "guideline": "Minimize the user's memory load by making objects, actions, and options visible rather than requiring recall across screens.",
    "source_book": "Usability Engineering",
    "category": "Recognition rather than recall",
    "activity": "Interface design"
  },
  {
    "guideline": "Keep interfaces clean and focused by removing irrelevant, decorative, or rarely needed information that competes with primary content.",
    "source_book": "Usability Engineering",
    "category": "Aesthetic and minimalist design",
    "activity": "Visual and interface design"
  },
  {
    "guideline": "Provide concise, searchable, and task-oriented help documentation that focuses on concrete steps users can follow.",
    "source_book": "Usability Engineering",
    "category": "Help and documentation",
    "activity": "Documentation and user support"
  },
  {
    "guideline": "Offer keyboard shortcuts, macros, and customization options so experienced users can accelerate frequent tasks.",
    "source_book": "Designing the User Interface",
    "category": "Flexibility and efficiency of use",
    "activity": "Interaction design"
  },
  {
    "guideline": "Design sequences of actions with a clear beginning, middle, and end, giving users a sense of closure upon completion.",
    "source_book": "Designing the User Interface",
    "category": "Dialog closure",
    "activity": "Interaction flow design"
  },
  {
    "guideline": "Support an internal locus of control by ensuring users initiate actions rather than feeling forced or surprised by automated system changes.",
    "source_book": "Designing the User Interface",
    "category": "Internal locus of control",
    "activity": "Interaction design"
  },
  {
    "guideline": "Accommodate diverse user abilities, devices, and environments through scalable text, keyboard access, and screen-reader compatibility.",
    "source_book": "Designing the User Interface",
    "category": "Universal usability",
    "activity": "Accessibility design and testing"
  },
  {
    "guideline": "Design controls with clear visual cues and physical or digital affordances that naturally communicate how they should be operated.",
    "source_book": "The Design of Everyday Things",
    "category": "Affordances and signifiers",
    "activity": "Requirements analysis and design"
  },
  {
    "guideline": "Align the spatial layout of controls closely with the real-world objects or actions they affect to make interactions intuitive.",
    "source_book": "The Design of Everyday Things",
    "category": "Natural mapping",
    "activity": "Layout and spatial design"
  },
  {
    "guideline": "Use physical, logical, or visual constraints to guide users toward valid inputs and prevent impossible or destructive selections.",
    "source_book": "The Design of Everyday Things",
    "category": "Constraints",
    "activity": "Interface design"
  },
  {
    "guideline": "Establish a clear visual hierarchy so the most important page elements stand out immediately through size, contrast, and grouping.",
    "source_book": "Don't Make Me Think",
    "category": "Visual hierarchy",
    "activity": "Visual and layout design"
  },
  {
    "guideline": "Design pages for effortless scanning rather than deep reading by using clear headings, short paragraphs, and bulleted lists.",
    "source_book": "Don't Make Me Think",
    "category": "Scannability",
    "activity": "Content and information architecture"
  },
  {
    "guideline": "Provide persistent, self-evident navigation cues so users always know where they are, where they have been, and where they can go.",
    "source_book": "Don't Make Me Think",
    "category": "Navigation and wayfinding",
    "activity": "Information architecture"
  },
  {
    "guideline": "Make clickable elements look unmistakably interactive and eliminate any need for users to guess what is actionable.",
    "source_book": "Don't Make Me Think",
    "category": "Self-evident interaction",
    "activity": "Interface design"
  },
  {
    "guideline": "Place primary interactive targets close to the user's cursor or thumb zone and size them generously to speed up selection.",
    "source_book": "About Face",
    "category": "Fitts's Law and target sizing",
    "activity": "Layout and ergonomics"
  },
  {
    "guideline": "Limit the number of simultaneous choices in menus and toolbars to reduce decision time and cognitive overload.",
    "source_book": "About Face",
    "category": "Hick's Law and cognitive load",
    "activity": "Information architecture"
  },
  {
    "guideline": "Reveal advanced settings and secondary details progressively only when the user requests or needs them.",
    "source_book": "About Face",
    "category": "Progressive disclosure",
    "activity": "Interaction and workflow design"
  },
  {
    "guideline": "Eliminate unnecessary confirmation dialogs for reversible actions and reserve warnings strictly for high-risk, irreversible operations.",
    "source_book": "About Face",
    "category": "Direct manipulation and friction reduction",
    "activity": "Interaction design"
  },
  {
    "guideline": "Design interfaces around the user's primary mental model and goal-directed workflows rather than exposing the underlying database structure.",
    "source_book": "About Face",
    "category": "Goal-directed design",
    "activity": "Requirements analysis and design"
  }
]


def show_guideline(record, number=None):
    """Print one guideline in a readable format."""
    prefix = f"{number}. " if number is not None else ""
    print(f"\n{prefix}Guideline: {fill(record['guideline'], width=78, subsequent_indent='           ')}")
    print(f"   Source book: {record['source_book']}")
    print(f"   Category:    {record['category']}")
    print(f"   Life-cycle activity: {record['activity']}")


def list_all_guidelines():
    """Display every stored guideline."""
    print(f"\nStored interface design guidelines: {len(GUIDELINES)}")
    for index, record in enumerate(GUIDELINES, start=1):
        show_guideline(record, index)


def search_guidelines():
    """Search guideline text, category, activity, or source book."""
    query = input("Enter a keyword or source-book name: ").strip().casefold()
    if not query:
        print("Search cannot be empty.")
        return

    matches = [
        record for record in GUIDELINES
        if query in record["guideline"].casefold()
        or query in record["source_book"].casefold()
        or query in record["category"].casefold()
        or query in record["activity"].casefold()
    ]

    if not matches:
        print("No matching guidelines found. Try another keyword or source.")
        return

    print(f"\nFound {len(matches)} matching guideline(s):")
    for index, record in enumerate(matches, start=1):
        show_guideline(record, index)


def show_life_cycle_summary():
    """Group guidelines by their likely software life-cycle activity."""
    grouped = {}
    for record in GUIDELINES:
        grouped.setdefault(record["activity"], []).append(record)

    print("\nGuidelines classified by software life-cycle activity")
    print("=" * 58)
    for activity, records in sorted(grouped.items()):
        print(f"\n{activity} ({len(records)} guideline(s))")
        for record in records:
            print(f"  - {record['guideline']}")


def main():
    while True:
        print("\n" + "=" * 58)
        print("HCI: INTERFACE DESIGN GUIDELINES")
        print("=" * 58)
        print("1. Display all guidelines")
        print("2. Search by keyword or source book")
        print("3. Show life-cycle activity classification")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()
        if choice == "1":
            list_all_guidelines()
        elif choice == "2":
            search_guidelines()
        elif choice == "3":
            show_life_cycle_summary()
        elif choice == "4":
            print("Thank you for using the guideline search program.")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
