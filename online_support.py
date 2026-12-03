help_topics = {
    "login": "Open the login page, enter your registered email address and password, then select Login. If you forget your password, use the Forgot Password option.",
    "forgot password": "Select Forgot Password on the login page. Enter your registered email address and follow the password-reset link sent to your inbox.",
    "registration": "Select Sign Up or Register. Complete the required details, create a password, and submit the form to create your account.",
    "update profile": "Open your Profile or Account Settings page. Edit the details you want to change and select Save.",
    "change password": "Go to Account Settings, choose Change Password, enter your current password and a new password, then save the changes.",
    "search": "Enter a keyword in the search box and press Enter or select the Search button. Choose a result to view its details.",
    "upload file": "Select Upload File, choose a file from your device, and wait for the upload to finish. Check that the file type and size meet the system requirements.",
    "download file": "Open the required file and select Download. Choose a location on your device if prompted.",
    "submit assignment": "Open the assignment page, select Submit, attach your completed file, and confirm the submission. Check the status or receipt to verify it was submitted.",
    "view results": "Open the Results or Grades section of your account to view marks and feedback released by your instructor.",
    "notifications": "Open the Notifications section to read recent updates. Check your notification settings if you are not receiving alerts.",
    "contact support": "Open the Help or Contact Support page and submit your question with a clear description of the issue.",
    "internet connection": "Check that your device is connected to the internet. Refresh the page or reconnect to your network, then try again.",
    "browser problem": "Update your browser, clear its cache and cookies, and reopen the website. You can also try another supported browser.",
    "logout": "Select your profile icon or account menu and choose Log Out or Sign Out. Close the browser if you are using a shared device."
}


def search_help(query):
    query = query.lower().strip()
    matches = []

    for topic, answer in help_topics.items():
        if query in topic or query in answer.lower():
            matches.append((topic, answer))

    return matches


def main():
    print("=" * 45)
    print("           ONLINE HELP SYSTEM")
    print("=" * 45)
    print("Search for a help topic or type 'exit' to quit.")

    while True:
        query = input("\nEnter help topic: ").strip()

        if query.lower() == "exit":
            print("Thank you for using the Online Help System.")
            break

        if not query:
            print("Please enter a topic to search.")
            continue

        results = search_help(query)

        if results:
            print("\nSearch Results:")
            for topic, answer in results:
                print("\nTopic:", topic.title())
                print("Answer:", answer)
        else:
            print("No matching help topic was found.")
            print("Try keywords such as login, password, upload, assignment, or results.")


if __name__ == "__main__":
    main()
