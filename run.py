import pickle
import os

class Node:
    def __init__(self, question=None, guess=None):
        self.question = question
        self.guess = guess
        self.yes = None
        self.no = None

class Akinator:
    def __init__(self, filename="akinator_tree.pkl"):
        self.filename = filename
        self.root = self.load_tree() if os.path.exists(self.filename) else Node(guess="알베르트 아인슈타인")
    
    def play(self):
        current_node = self.root
        while current_node.question is not None:
            answer = input(current_node.question + " (예: 1/아니요: 2/모름: 3): ").strip().lower()
            if answer == "1":
                current_node = current_node.yes
            elif answer == "2":
                current_node = current_node.no
            elif answer == "3":
                print("다른 질문으로 넘어가거나 게임을 종료합니다.")
                return
            else:
                print("예, 아니요, 또는 모름으로 대답해 주세요.")
        
        guess = current_node.guess
        answer = input(f"{guess}를(을) 생각하고 계신가요? (예: 1/아니요: 2/모름: 3): ").strip().lower()
        if answer == "1":
            print(f"맞췄습니다! 그것은 {guess}였습니다.")
        elif answer == "2":
            print("포기합니다. 무엇을 생각하고 계셨나요?")
            new_guess = input("생각하고 있던 것을 입력해 주세요: ").strip()
            new_question = input(f"{new_guess}와(과) {guess}를 구별할 수 있는 질문을 입력해 주세요: ").strip()
            new_answer = input(f"답이 {new_guess}이라면 질문의 답은 무엇인가요? (예: 1/아니요: 2): ").strip().lower()
            
            new_node = Node(guess=new_guess)
            if new_answer == "1":
                current_node.yes = new_node
                current_node.no = Node(guess=guess)
            else:
                current_node.no = new_node
                current_node.yes = Node(guess=guess)
            
            current_node.question = new_question
            current_node.guess = None
        elif answer == "3":
            print("알겠습니다. 다음에 다시 시도해 봅시다.")
        else:
            print("예, 아니요, 또는 모름으로 대답해 주세요.")
        
        self.save_tree()

    def save_tree(self):
        with open(self.filename, "wb") as file:
            pickle.dump(self.root, file)
        print("게임 데이터가 저장되었습니다.")
    
    def load_tree(self):
        with open(self.filename, "rb") as file:
            tree = pickle.load(file)
        print("게임 데이터가 로드되었습니다.")
        return tree

    def modify_node(self):
        search_term = input("수정하고자 하는 질문 또는 답을 입력해 주세요: ").strip()
        nodes = self.find_nodes(self.root, search_term)
        if not nodes:
            print("일치하는 항목을 찾을 수 없습니다.")
            return
        
        for i, node in enumerate(nodes):
            print(f"{i + 1}: {node.question if node.question else node.guess}")
        
        choice = int(input("수정할 항목의 번호를 입력해 주세요: ")) - 1
        node_to_modify = nodes[choice]
        
        if node_to_modify.question:
            new_question = input("새로운 질문을 입력해 주세요: ").strip()
            node_to_modify.question = new_question
        elif node_to_modify.guess:
            new_guess = input("새로운 답을 입력해 주세요: ").strip()
            node_to_modify.guess = new_guess
        
        self.save_tree()
        print("항목이 수정되었습니다.")
    
    def find_nodes(self, current_node, search_term, found_nodes=None):
        if found_nodes is None:
            found_nodes = []
        
        if current_node.question and search_term in current_node.question:
            found_nodes.append(current_node)
        elif current_node.guess and search_term in current_node.guess:
            found_nodes.append(current_node)
        
        if current_node.yes:
            self.find_nodes(current_node.yes, search_term, found_nodes)
        if current_node.no:
            self.find_nodes(current_node.no, search_term, found_nodes)
        
        return found_nodes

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
            akinator.modify_node()
        elif choice == "3":
            break
        else:
            print("잘못된 입력입니다. 다시 시도해 주세요.")
