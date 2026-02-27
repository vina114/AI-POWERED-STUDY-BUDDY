def generate_quiz(base, num_q, ask_ai):
    questions = []
    seen_questions = set()
    attempts = 0
    max_attempts = 5

    while len(questions) < num_q and attempts < max_attempts:
        remaining = num_q - len(questions)
        attempts += 1

        prompt = f"""
        Create EXACTLY {remaining} multiple-choice questions.

        RULES (STRICT):
        - Each question must have ONLY ONE correct answer
        - No 'All of the above' or multiple correct options
        - Avoid repeating previous questions
        - Follow the format EXACTLY

        FORMAT:
        Q1. Question text
        A. option
        B. option
        C. option
        D. option
        Answer: B

        Content:
        {base}
        """

        raw_quiz = ask_ai(prompt)
        blocks = raw_quiz.split("Q")[1:]

        for block in blocks:
            lines = block.strip().split("\n")
            if not lines:
                continue

            question = lines[0]
            if "." in question:
                question = question.split(".", 1)[1].strip()

            if question.lower() in seen_questions:
                continue

            options = []
            correct = ""

            for line in lines[1:]:
                line = line.strip()
                if line.startswith(("A.", "B.", "C.", "D.")):
                    options.append(line[2:].strip())
                elif line.lower().startswith("answer"):
                    correct = line.split(":")[-1].strip().upper()

            if len(options) == 4 and correct in ["A", "B", "C", "D"]:
                questions.append({
                    "question": question,
                    "options": options,
                    "correct": correct
                })
                seen_questions.add(question.lower())

            if len(questions) >= num_q:
                break

    return questions