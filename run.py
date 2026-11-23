import pickle
import os
import random

class Akinator:
    def __init__(self, filename="akinator_data.pkl"):
        self.filename = filename
        self.questions, self.answers = self.load_data() if os.path.exists(self.filename) else self.create_initial_data()
    
    def create_initial_data(self):
        questions = {
            "사람인가요?": ["yes", "no"],
            "정치인인가요?": ["yes", "no"],
            "한국인인가요?": ["yes", "no"],
            "더불어민주당 소속인가요?": ["yes", "no"]
        }
        answers = {
            "문재인": {"사람인가요?": "yes", "정치인인가요?": "yes", "한국인인가요?": "yes", "더불어민주당 소속인가요?": "yes"},
            "도널드 트럼프": {"사람인가요?": "yes", "정치인인가요?": "yes", "한국인인가요?": "no", "더불어민주당 소속인가요?": "no"},
            "알베르트 아인슈타인": {"사람인가요?": "yes", "정치인인가요?": "no", "한국인인가요?": "no", "더불어민주당 소속인가요?": "no"}
        }
        return questions, answers

    def play(self):
        possible_answers = self.answers.copy()
        asked_questions = set()
        
        while len(possible_answers) > 1:
            question = self.pick_question(asked_questions)
            asked_questions.add(question)
            answer = input(question + " (예: 1/아니요: 2/모름: 3): ").strip().lower()
            
            if answer == "1":
                answer = "yes"
            elif answer == "2":
                answer = "no"
            elif answer == "3":
                print("모른다고 답변하셨습니다. 다른 질문으로 넘어갑니다.")
                continue
            else:
                print("예, 아니요, 또는 모름으로 대답해 주세요.")
                continue
            
            possible_answers = {k: v for k, v in possible_answers.items() if v.get(question) == answer}
        
        if len(possible_answers) == 1:
            guess = next(iter(possible_answers.keys()))
            confirmation = input(f"맞췄습니다! 그것은 {guess}였습니다. 맞나요? (예: 1/아니요: 2): ").strip().lower()
            if confirmation == "1":
                print(f"좋습니다! {guess}를 맞췄습니다.")
            else:
                self.handle_incorrect_guess(guess)
        else:
            self.handle_incorrect_guess(None)

    def handle_incorrect_guess(self, guess):
        print("포기합니다. 무엇을 생각하고 계셨나요?")
        new_guess = input("생각하고 있던 것을 입력해 주세요: ").strip()
        
        if guess:
            distinguishing_question = input(f"{guess}와 {new_guess}를 구별할 수 있는 질문을 입력해 주세요: ").strip()
            correct_answer_for_new_guess = input(f"{new_guess}에 대한 '{distinguishing_question}'의 답변을 입력해 주세요 (예: 1/아니요: 2): ").strip().lower()
            correct_answer_for_new_guess = "yes" if correct_answer_for_new_guess == "1" else "no"

            self.questions[distinguishing_question] = ["yes", "no"]
            self.answers[new_guess] = {q: self.answers[guess].get(q) for q in self.questions}
            self.answers[new_guess][distinguishing_question] = correct_answer_for_new_guess
            self.answers[guess][distinguishing_question] = "no" if correct_answer_for_new_guess == "yes" else "yes"
        else:
            self.answers[new_guess] = {q: None for q in self.questions}
        
        self.save_data()
        print("새로운 답변이 추가되었습니다.")

    def pick_question(self, asked_questions):
        unasked_questions = set(self.questions.keys()) - asked_questions
        return random.choice(list(unasked_questions))
    
    def save_data(self):
        with open(self.filename, "wb") as file:
            pickle.dump((self.questions, self.answers), file)
        print("게임 데이터가 저장되었습니다.")
    
    def load_data(self):
        with open(self.filename, "rb") as file:
            questions, answers = pickle.load(file)
        print("게임 데이터가 로드되었습니다.")
        return questions, answers

    def modify_data(self):
        option = input("1: 질문 수정 / 2: 답변 수정: ").strip()
        if option == "1":
            self.modify_question()
        elif option == "2":
            self.modify_answer()
        else:
            print("잘못된 입력입니다.")
    
    def modify_question(self):
        old_question = input("수정할 질문을 입력해 주세요: ").strip()
        if old_question not in self.questions:
            print("해당 질문이 존재하지 않습니다.")
            return
        new_question = input("새로운 질문을 입력해 주세요: ").strip()
        self.questions[new_question] = self.questions.pop(old_question)
        for answer in self.answers.values():
            if old_question in answer:
                answer[new_question] = answer.pop(old_question)
        self.save_data()
        print("질문이 수정되었습니다.")
    
    def modify_answer(self):
        person = input("수정할 답변의 인물을 입력해 주세요: ").strip()
        if person not in self.answers:
            print("해당 인물이 존재하지 않습니다.")
            return
        question = input("수정할 질문을 입력해 주세요: ").strip()
        if question not in self.questions:
            print("해당 질문이 존재하지 않습니다.")
            return
        new_answer = input(f"{question}에 대한 새로운 답변을 입력해 주세요 (예: 1/아니요: 2): ").strip().lower()
        if new_answer == "1":
            self.answers[person][question] = "yes"
        elif new_answer == "2":
            self.answers[person][question] = "no"
        else:
            print("잘못된 입력입니다.")
            return
        self.save_data()
        print("답변이 수정되었습니다.")

if __name__ == "__main__":
    akinator = Akinator()
    while True:
        print("1: 게임 플레이")
        print("2: 항목 수정")
        print("3: 종료")
        choice = input("선택을 입력해 주세요 (1/2/3): ").strip()
        
        if choice == "1":
            akinator.play()
        elif choice == "2":
            akinator.modify_data()
        elif choice == "3":
            break
        else:
            print("잘못된 입력입니다. 다시 시도해 주세요.")
