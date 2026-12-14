from itertools import combinations
import pandas as pd


def print_results(title, results):
    print(f"\n{title} ({len(results)})")
    for line in results or ["Случаев для проверки нет."]:
        print(f"  {line}")


exams = pd.read_csv("exam.csv")
answers = pd.read_csv("user_answer.csv")

exams["start_date"] = pd.to_datetime(exams["start_date"], format="%Y-%m-%d %H:%M:%S")
answers["time"] = pd.to_datetime(answers["time"], format="%Y-%m-%d %H-%M-%S")

for exam in exams.itertuples(index=False):
    data = answers[answers["exam_id"] == exam.id].sort_values("task_ind") # берем ответы текущего экзамена и сортируем
    attempts = {} # ответы студентов
    tasks = list(range(1, exam.tasks_cnt + 1)) # список номеров заданий

    for user_id, rows in data.groupby("user_id"): # id студента и его ответы
        if rows["task_ind"].tolist() != tasks or not rows["time"].is_monotonic_increasing: # список заданий студента отличается от ожидаемого OR следующее задание было отправлено раньше предыдущего
            continue
        if rows["time"].iloc[0] >= exam.start_date: # ответ отправлен в момент начала экзамена или позже
            attempts[user_id] = list(rows.itertuples(index=False)) # записываем id студента и его ответы

    print(f"\nЭкзамен {exam.id}. В анализе {len(attempts)} полных попыток.")

    data = data[data["user_id"].isin(attempts)] # студенты, чьи попытки прошли проверки
    wrong = data[data["verdict"] == "WA"] # все строки с неправильными ответами
    frequency = wrong.groupby("task_ind")["answer"].value_counts(normalize=True).to_dict() # доля неправильного варианта среди ошибок


    # 1. Обмен во время экзамена. 2. Передача набора ответов после завершения.
    exchange, handoff = [], []
    for a, b in combinations(attempts, 2): # перебор всех пар студентов
        left, right = attempts[a], attempts[b] # ответы студентов a и b
        same = [(x, y) for x, y in zip(left, right) if x.answer == y.answer] #у1 совпавшие ответы
        errors = [(x, y) for x, y in same if x.verdict == y.verdict == "WA"] #у2 совпавшие неправильные ответы
        close = sum(abs((x.time - y.time).total_seconds()) <= 30 for x, y in errors) #у3 с кол-во общих неверных ответов с разницей не больше 30 секунд
        if close >= 3:
            exchange.append(f"{a} и {b}: {close} совпавших ошибок с разницей до 30 с.")

        gap = (max(left[0].time, right[0].time) - min(left[-1].time, right[-1].time)).total_seconds() # разрыв между попытками
        if 0 <= gap <= 300:
            rare = sum(frequency[x.task_ind, x.answer] <= 0.15 for x, _ in errors) # кол-во общих неправильных редких ответов
            many_errors = len(same) == exam.tasks_cnt and len(errors) >= 8 #у1 ответы совпали на всех заданиях AND не меньше восьми одинаковых неправильных ответов
            rare_errors = len(same) >= 0.75 * exam.tasks_cnt and rare >= 2 #у2 совпало не меньше 75% всех ответов AND хотя бы две одинаковые редкие ошибки
            if many_errors or rare_errors:
                handoff.append(f"{a} и {b}: {len(same)}/{exam.tasks_cnt} совпадений, "
                               f"ошибок {len(errors)}, редких {rare}, разрыв {gap:g} с.")

    print_results("1. Обмен ответами во время экзамена", exchange)
    print_results("2. Передача набора ответов после завершения", handoff)
