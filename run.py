import json
import os
import random
import math
from collections import defaultdict

class Akinator:
    def __init__(self, filename="akinator_data.json"):
        self.filename = filename
        self.questions, self.answers = self.load_data() if os.path.exists(self.filename) else self.create_initial_data()

    def create_initial_data(self):
        questions = {
            "한국인인가요?"
        }
        answers = {
            "1": {"name": "문재인", "한국인인가요?": [1, 0, 0, 1, 0], "description": "대한민국의 제19대 대통령"},
            "2": {"name": "도널드 트럼프", "한국인인가요?": [0, 1, 0, 0, 0], "description": "미국의 제45대 대통령"}
        }
        return questions, answers

    def play(self):
        possible_answers = self.answers.copy()
        asked_questions = set()
        user_ans = []

        while len(possible_answers) > 1 and len(asked_questions) < len(self.questions):
            question = self.pick_question(possible_answers, asked_questions)
            asked_questions.add(question)

            answer = input(question + " (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if answer in ["1", "2", "3", "4", "5"]:
                user_ans.append((question, int(answer) - 1))  # Save question and user's answer

            # Filter possible answers
            possible_answers = {k: v for k, v in possible_answers.items() if self.is_possible_answer(v, user_ans)}

            if len(possible_answers) == 1:
                guessed_id = list(possible_answers.keys())[0]
                guessed_answer = self.answers[guessed_id]['name']
                description = self.answers[guessed_id].get("description", "설명이 없습니다")
                correct = input(f"맞혔습니다! 그것은 {guessed_answer} ({description})였습니다. 맞나요? (예: 1/아니요: 2/설명 수정: 3): ").strip().lower()
                if correct == "1":
                    print("좋습니다! 맞혔습니다.")
                    self.update_correct_answer(guessed_id, user_ans)
                elif correct == "3":
                    self.modify_description(guessed_id)
                else:
                    self.handle_incorrect_guess(guessed_id, user_ans)
                break
            elif len(possible_answers) == 0:
                self.give_up_and_learn(user_ans)
                break
            elif len(possible_answers) > 1 and len(asked_questions) == len(self.questions):
                guessed_id = random.choice(list(possible_answers.keys()))
                guessed_answer = self.answers[guessed_id]['name']
                description = self.answers[guessed_id].get("description", "설명이 없습니다")
                correct = input(f"맞혔습니다! 그것은 {guessed_answer} ({description})였습니다. 맞나요? (예: 1/아니요: 2/설명 수정: 3): ").strip().lower()

                if correct == "1":
                    print("좋습니다! 맞혔습니다.")
                    self.update_correct_answer(guessed_id, user_ans)
                elif correct == "3":
                    self.modify_description(guessed_id)
                else:
                    self.handle_incorrect_guess(guessed_id, user_ans)
                break

    def update_correct_answer(self, correct_id, user_ans):
        if correct_id not in self.answers:
            self.answers[correct_id] = {"name": input(f"{correct_id}에 대한 이름을 입력해 주세요: ").strip(),
                                        "description": input(f"{correct_id}에 대한 설명을 입력해 주세요: ").strip()}

        for q, a in user_ans:
            if q not in self.answers[correct_id]:
                self.answers[correct_id][q] = [0, 0, 0, 0, 0]
            self.answers[correct_id][q][a] += 1

        self.save_data()
        print("선택 리스트가 업데이트되었습니다.")

    def handle_incorrect_guess(self, guessed_id, user_ans):
        print("틀렸습니다.")
        correct_name = input("누구를 생각하고 계셨나요? ").strip()
        matching_people = [char_id for char_id, char_data in self.answers.items() if char_data['name'] == correct_name]

        if len(matching_people) == 0:
            description = input(f"{correct_name}에 대한 설명을 입력해 주세요: ").strip()
            distinguishing_question = input(f"{self.answers[guessed_id]['name']}와 {correct_name}를 구별할 수 있는 질문을 입력해 주세요: ").strip()
            correct_answer_value = input(f"{correct_name}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if distinguishing_question not in self.questions:
                self.questions.add(distinguishing_question)

            correct_id = str(max(map(int, self.answers.keys()), default=0) + 1)
            self.answers[correct_id] = {"name": correct_name, "description": description}

            for q, a in user_ans:
                if q not in self.answers[correct_id]:
                    self.answers[correct_id][q] = [0, 0, 0, 0, 0]
                self.answers[correct_id][q][a] += 1

            if distinguishing_question not in self.answers[correct_id]:
                self.answers[correct_id][distinguishing_question] = [0, 0, 0, 0, 0]
            self.answers[correct_id][distinguishing_question][int(correct_answer_value) - 1] += 1

            guess_value = input(f"{self.answers[guessed_id]['name']}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if guessed_id not in self.answers:
                self.answers[guessed_id] = {"name": f"Character {guessed_id}"}

            if distinguishing_question not in self.answers[guessed_id]:
                self.answers[guessed_id][distinguishing_question] = [0, 0, 0, 0, 0]
            self.answers[guessed_id][distinguishing_question][int(guess_value) - 1] += 1

            self.save_data()
            print("새로운 선택이 추가되었습니다.")

        elif len(matching_people) == 1:
            correct_id = matching_people[0]
            description = self.answers[correct_id].get("description", "설명이 없습니다")
            distinguishing_question = input(f"{self.answers[guessed_id]['name']}와 {self.answers[correct_id]['name']}를 구별할 수 있는 질문을 입력해 주세요: ").strip()
            correct_answer_value = input(f"{self.answers[correct_id]['name']}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if distinguishing_question not in self.questions:
                self.questions.add(distinguishing_question)

            for q, a in user_ans:
                if q not in self.answers[correct_id]:
                    self.answers[correct_id][q] = [0, 0, 0, 0, 0]
                self.answers[correct_id][q][a] += 1

            if distinguishing_question not in self.answers[correct_id]:
                self.answers[correct_id][distinguishing_question] = [0, 0, 0, 0, 0]
            self.answers[correct_id][distinguishing_question][int(correct_answer_value) - 1] += 1

            guess_value = input(f"{self.answers[guessed_id]['name']}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if guessed_id not in self.answers:
                self.answers[guessed_id] = {"name": f"Character {guessed_id}"}

            if distinguishing_question not in self.answers[guessed_id]:
                self.answers[guessed_id][distinguishing_question] = [0, 0, 0, 0, 0]
            self.answers[guessed_id][distinguishing_question][int(guess_value) - 1] += 1

            self.save_data()
            print("새로운 선택이 추가되었습니다.")

        else:  # len(matching_people) > 1
            print(f"여러 명의 '{correct_name}'이(가) 있습니다. 다음은 그들의 설명입니다:")
            for char_id in matching_people:
                description = self.answers[char_id].get("description", "설명이 없습니다")
                print(f"{char_id}: {self.answers[char_id]['name']} - {description}")

            correct_id = input(f"어느 '{correct_name}'에 대해 말씀하시는 건가요? ").strip()
            description = input(f"{correct_name}에 대한 설명을 입력해 주세요: ").strip()
            distinguishing_question = input(f"{self.answers[guessed_id]['name']}와 {self.answers[correct_id]['name']}를 구별할 수 있는 질문을 입력해 주세요: ").strip()
            correct_answer_value = input(f"{self.answers[correct_id]['name']}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if distinguishing_question not in self.questions:
                self.questions.add(distinguishing_question)

            for q, a in user_ans:
                if q not in self.answers[correct_id]:
                    self.answers[correct_id][q] = [0, 0, 0, 0, 0]
                self.answers[correct_id][q][a] += 1

            if distinguishing_question not in self.answers[correct_id]:
                self.answers[correct_id][distinguishing_question] = [0, 0, 0, 0, 0]
            self.answers[correct_id][distinguishing_question][int(correct_answer_value) - 1] += 1

            guess_value = input(f"{self.answers[guessed_id]['name']}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2/모름: 3/그럴 겁니다: 4/아닐 겁니다: 5): ").strip().lower()

            if guessed_id not in self.answers:
                self.answers[guessed_id] = {"name": f"Character {guessed_id}"}

            if distinguishing_question not in self.answers[guessed_id]:
                self.answers[guessed_id][distinguishing_question] = [0, 0, 0, 0, 0]
            self.answers[guessed_id][distinguishing_question][int(guess_value) - 1] += 1

            self.save_data()
            print("새로운 선택이 추가되었습니다.")

    def give_up_and_learn(self, user_ans):
        print("포기합니다. 무엇을 생각하고 계셨나요?")
        correct_name = input("생각하고 있던 것을 입력해 주세요: ").strip()
        matching_people = [char_id for char_id, char_data in self.answers.items() if char_data['name'] == correct_name]

        if len(matching_people) == 0:
            description = input(f"{correct_name}에 대한 설명을 입력해 주세요: ").strip()
            correct_id = str(max(map(int, self.answers.keys()), default=0) + 1)
            self.answers[correct_id] = {"name": correct_name, "description": description}

            for q, a in user_ans:
                if q not in self.answers[correct_id]:
                    self.answers[correct_id][q] = [0, 0, 0, 0, 0]
                self.answers[correct_id][q][a] += 1

        elif len(matching_people) == 1:
            correct_id = matching_people[0]
            description = self.answers[correct_id].get("description", "설명이 없습니다")

            for q, a in user_ans:
                if q not in self.answers[correct_id]:
                    self.answers[correct_id][q] = [0, 0, 0, 0, 0]
                self.answers[correct_id][q][a] += 1

        else:  # len(matching_people) > 1
            print(f"여러 명의 '{correct_name}'이(가) 있습니다. 다음은 그들의 설명입니다:")
            for char_id in matching_people:
                description = self.answers[char_id].get("description", "설명이 없습니다")
                print(f"{char_id}: {self.answers[char_id]['name']} - {description}")

            correct_id = input(f"어느 '{correct_name}'에 대해 말씀하시는 건가요? ").strip()
            description = input(f"{correct_name}에 대한 설명을 입력해 주세요: ").strip()

            for q, a in user_ans:
                if q not in self.answers[correct_id]:
                    self.answers[correct_id][q] = [0, 0, 0, 0, 0]
                self.answers[correct_id][q][a] += 1

        self.save_data()
        print("새로운 답변이 추가되었습니다.")

    def modify_description(self, person_id):
        if person_id in self.answers:
            new_description = input(f"{self.answers[person_id]['name']}에 대한 새로운 설명을 입력해 주세요: ").strip()
            self.answers[person_id]["description"] = new_description
            self.save_data()
            print(f"{self.answers[person_id]['name']}의 설명이 수정되었습니다.")
        else:
            print(f"{person_id}에 대한 데이터가 존재하지 않습니다.")

    def is_possible_answer(self, person_answers, user_ans):
        for q, a in user_ans:
            if q in person_answers and person_answers[q][a] == 0:
                return False
        return True

    def pick_question(self, possible_answers, asked_questions):
        best_question = None
        best_entropy = -1

        for question in self.questions - asked_questions:
            # Calculate the entropy for the current question
            entropy = self.calculate_entropy(possible_answers, question)
            if entropy > best_entropy:
                best_entropy = entropy
                best_question = question

        return best_question

    def calculate_entropy(self, possible_answers, question):
        answer_counts = [0] * 5
        total_count = 0

        for answers in possible_answers.values():
            if question in answers:
                for i in range(5):
                    answer_counts[i] += answers[question][i]
                total_count += sum(answers[question])

        entropy = 0
        for count in answer_counts:
            probability = count / total_count if total_count else 0
            if probability > 0:
                entropy -= probability * math.log2(probability)

        return entropy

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
    while True:
        print("1. 게임 시작")
        print("2. 설명 수정")
        choice = input("입력: ").strip().lower()
        print()
        if choice == "1":
            akinator.play()
        elif choice == "2":
            person_id = int(input("설명을 수정할 캐릭터의 ID를 입력해 주세요: ").strip())
            akinator.modify_description(person_id)
        else:
            print("잘못된 입력입니다. 다시 시도해 주세요.")
        
        if input("다시 플레이하시겠습니까? (예: 1/아니요: 2): ").strip().lower() != "1":
            break
        print()
