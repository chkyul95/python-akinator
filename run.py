import json
import os
import random

class Akinator:
    def __init__(self, filename="akinator_data.json"):
        self.filename = filename
        self.questions, self.answers = self.load_data() if os.path.exists(self.filename) else self.create_initial_data()

    def create_initial_data(self):
        questions = {"한국인인가요?"}
        answers = {
            "문재인": {"한국인인가요?": [1, 0, 0, 0, 0]},  # Example answer data
            "도널드 트럼프": {"한국인인가요?": [0, 1, 0, 0, 0]},  # Example answer data
        }
        return questions, answers

    def play(self):
        while True:
            possible_answers = self.answers.copy()
            asked_questions = set()
            user_ans = []

            while len(possible_answers) > 1 and len(asked_questions) < len(self.questions):
                question = self.pick_question(asked_questions)
                asked_questions.add(question)

                answer = input(question + " (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

                if answer in ["1", "2", "3", "4", "5"]:
                    user_ans.append((question, int(answer) - 1))  # Save question and user's answer

                # Filter possible answers
                possible_answers = {k: v for k, v in possible_answers.items() if self.is_possible_answer(v, user_ans)}

            if len(possible_answers) == 1:
                guessed_answer = list(possible_answers.keys())[0]
                correct = input(f"맞췄습니다! 그것은 {guessed_answer}였습니다. 맞나요? (예: 1/아니요: 2): ").strip().lower()
                if correct == "1":
                    print("좋습니다! 맞췄습니다.")
                else:
                    self.handle_incorrect_guess(guessed_answer, user_ans)
            else:
                self.give_up_and_learn(user_ans)

            if input("다시 플레이하시겠습니까? (예: 1/아니요: 2): ").strip().lower() != "1":
                break

    def handle_incorrect_guess(self, guess, user_ans):
        print("틀렸습니다. 더 공부하겠습니다.")
        correct_answer = input("누구를 생각하고 계셨나요? ").strip()
        distinguishing_question = input(f"{guess}와 {correct_answer}를 구별할 수 있는 질문을 입력해 주세요: ").strip()
        correct_answer_value = input(f"{correct_answer}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

        if distinguishing_question not in self.questions:
            self.questions.add(distinguishing_question)

        if correct_answer not in self.answers:
            self.answers[correct_answer] = {}

        for q, a in user_ans:
            if q not in self.answers[correct_answer]:
                self.answers[correct_answer][q] = [0, 0, 0, 0, 0]
            self.answers[correct_answer][q][a] += 1

        if distinguishing_question not in self.answers[correct_answer]:
            self.answers[correct_answer][distinguishing_question] = [0, 0, 0, 0, 0]
        self.answers[correct_answer][distinguishing_question][int(correct_answer_value) - 1] += 1

        self.save_data()
        print("새로운 선택이 추가되었습니다.")

    def give_up_and_learn(self, user_ans):
        print("포기합니다. 무엇을 생각하고 계셨나요?")
        correct_answer = input("생각하고 있던 것을 입력해 주세요: ").strip()

        if correct_answer not in self.answers:
            self.answers[correct_answer] = {}

        for q, a in user_ans:
            if q not in self.answers[correct_answer]:
                self.answers[correct_answer][q] = [0, 0, 0, 0, 0]
            self.answers[correct_answer][q][a] += 1

        self.save_data()
        print("새로운 답변이 추가되었습니다.")

    def is_possible_answer(self, person_answers, user_ans):
        for q, a in user_ans:
            if q in person_answers and person_answers[q][a] == 0:
                return False
        return True

    def pick_question(self, asked_questions):
        unasked_questions = list(self.questions - asked_questions)
        return random.choice(unasked_questions)

    def save_data(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            data = {
                "questions": list(self.questions),
                "answers": self.answers
            }
            json.dump(data, file, ensure_ascii=False, indent=4)
        print("데이터가 저장되었습니다.")

    def load_data(self):
        with open(self.filename, "r", encoding="utf-8") as file:
            data = json.load(file)
            return set(data["questions"]), data["answers"]

if __name__ == "__main__":
    akinator = Akinator()
    akinator.play()
