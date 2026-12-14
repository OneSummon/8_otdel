import pandas as pd

exams = pd.read_csv("exam.csv")
answers = pd.read_csv("user_answer.csv")


exam_1 = next(exams[exams["id"] == 1].itertuples(index=False))
exam_2 = next(exams[exams["id"] == 2].itertuples(index=False))

def get_attempts(exam):
    data = answers[answers["exam_id"] == exam.id].sort_values("task_ind") # берем ответы текущего экзамена и сортируем
    attempts = {} # ответы студентов
    tasks = list(range(1, exam.tasks_cnt + 1)) # список номеров заданий

    for user_id, rows in data.groupby("user_id"): # id студента и его ответы
        if rows["task_ind"].tolist() != tasks or not rows["time"].is_monotonic_increasing: # список заданий студента отличается от ожидаемого OR следующее задание было отправлено раньше предыдущего
            continue
        if rows["time"].iloc[0] >= exam.start_date: # ответ отправлен в момент начала экзамена или позже
            attempts[user_id] = list(rows.itertuples(index=False)) # записываем id студента и его ответы

    return attempts


attempts = get_attempts(exam_1)

# print(attempts[])