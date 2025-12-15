import tkinter as tk
from tkinter import messagebox

# 보드
GRID_COUNT = 15
CANVAS_SIZE = 660
MARGIN = 30
STONE_RADIUS = 18
STAR_RADIUS = 5
BACKGROUND = "#E6C07B"

current_stone = "black"  # 흑차례
game_over = False # 게임 오버

def draw_board(canvas):
    inner_size = CANVAS_SIZE - 2 * MARGIN
    cell = inner_size / (GRID_COUNT - 1)

    canvas.create_rectangle(0, 0, CANVAS_SIZE, CANVAS_SIZE,
                            fill=BACKGROUND, width=0)

    # 선 그리기
    for i in range(GRID_COUNT):
        x = MARGIN + i * cell
        canvas.create_line(x, MARGIN, x, CANVAS_SIZE - MARGIN, width=2, fill="#3b2f2f")
        canvas.create_line(MARGIN, x, CANVAS_SIZE - MARGIN, x, width=2, fill="#3b2f2f")

    # 화점
    star_indices = [3, 7, 11] if GRID_COUNT == 15 else [int((GRID_COUNT-1)/2)]
    for i in star_indices:
        for j in star_indices:
            cx = MARGIN + i * cell
            cy = MARGIN + j * cell
            canvas.create_oval(cx - STAR_RADIUS, cy - STAR_RADIUS, cx + STAR_RADIUS, cy + STAR_RADIUS,
                               fill="#3b2f2f", outline="")


def nearest_intersection(x, y):
    #클릭한곳 가장 가까운 곳 좌표
    inner_size = CANVAS_SIZE - 2 * MARGIN
    cell = inner_size / (GRID_COUNT - 1)

    # 좌표 변환
    col = round((x - MARGIN) / cell)
    row = round((y - MARGIN) / cell)

    # 범위 벗어나면 무시
    if not (0 <= row < GRID_COUNT and 0 <= col < GRID_COUNT):
        return None

    # 실제 좌표 반환
    snap_x = MARGIN + col * cell
    snap_y = MARGIN + row * cell

    return snap_x, snap_y, row, col


def on_click(event, root, canvas, board):
    global current_stone, game_over, tk

    print(game_over)
    if game_over:
        return

    pos = nearest_intersection(event.x, event.y)
    if pos is None:
        return

    x, y, row, col = pos

    # 이미 돌이 있으면 무시
    if board[row][col] is not None:
        return

    # 돌 그리기
    color = "black" if current_stone == "black" else "white"
    outline = "black" if current_stone == "white" else ""

    canvas.create_oval(
        x - STONE_RADIUS, y - STONE_RADIUS,
        x + STONE_RADIUS, y + STONE_RADIUS,
        fill=color, outline=outline, width=2
    )

    # 보드에 저장
    board[row][col] = current_stone

    if(check_win(board, row, col)):
        print(f"{current_stone} 승리!")
        game_over = True
        show_custom_popup(root, canvas, board)
        # messagebox.showinfo("게임 종료", f"{current_stone} 승리!")
        return

    # 턴 바꾸기
    current_stone = "white" if current_stone == "black" else "black"


def check_win(board, row, col):
    # 승리 조건 확인
    color = board[row][col]
    if color is None:
        return False

    length_count = [0, 0, 0, 0, 0, 0, 0, 0]
    for i, (dx, dy) in enumerate([(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]):
        length_count[i] += check_direction(board, row, col, dx, dy, color)

    print(length_count)

    if(
        (length_count[0] + length_count[7] >= 4) or
        (length_count[1] + length_count[6] >= 4) or
        (length_count[2] + length_count[5] >= 4) or
        (length_count[3] + length_count[4] >= 4)
    ):
        return True
    return False
        

def check_direction(board, row, col, dx, dy, color):
    count = 0
    for i in range(1, 5):
        nx = row + dx * i
        ny = col + dy * i
        if 0 <= nx < GRID_COUNT and 0 <= ny < GRID_COUNT and board[nx][ny] == color:
            count += 1
        else:
            break
    return count

def show_custom_popup(root, canvas, board):
    popup = tk.Toplevel(root)
    popup.transient(root)  # 부모창 위에 고정

    popup.title("게임 종료")

    # 팝업 가운데 정렬
    popup.geometry("250x120")

    # 메시지
    label = tk.Label(popup, text="게임이 끝났습니다.", font=("Arial", 12))
    label.pack(pady=15)

    # 버튼 영역
    button_frame = tk.Frame(popup)
    button_frame.pack()

    # 다시하기 버튼
    def restart():
        print("다시하기 클릭!")
        popup.destroy()  # 팝업 닫기
        # 여기서 실제 게임 리셋 함수를 호출하면 됨
        reset_game(root, canvas, board)
        return

    restart_btn = tk.Button(button_frame, text="다시하기", width=10, command=restart)
    restart_btn.grid(row=0, column=0, padx=10)

    # 종료 버튼
    def quit_game():
        print("종료 클릭!")
        root.destroy()  # 프로그램 종료

    quit_btn = tk.Button(button_frame, text="종료", width=10, command=quit_game)
    quit_btn.grid(row=0, column=1, padx=10)

    popup.update_idletasks()
    w, h = 300, 150
    x = root.winfo_x() + (root.winfo_width() // 2) - (w // 2)
    y = root.winfo_y() + (root.winfo_height() // 2) - (h // 2)

    popup.geometry(f"{w}x{h}+{x}+{y}")


    popup.grab_set()       # 입력 포커스 독점
    root.wait_window(popup)  # 닫힐 때까지 대기

def reset_game(root, canvas, board):
    global current_stone, game_over
    current_stone = "black"
    game_over = False
    print(game_over)
    canvas.delete("all")
    for y in range(GRID_COUNT):
        for x in range(GRID_COUNT):
            board[y][x] = None
    draw_board(canvas)
    return

def main():
    root = tk.Tk()
    root.title("파이썬 오목")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE)
    canvas.pack()
    draw_board(canvas)


    # 15 x 15 보드
    board = [[None for _ in range(GRID_COUNT)] for _ in range(GRID_COUNT)]

    # 클릭 이벤트 바인딩
    canvas.bind("<Button-1>", lambda e: on_click(e, root, canvas, board))

    root.mainloop()


if __name__ == "__main__":
    main()
