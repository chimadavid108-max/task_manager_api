def test_user_b_does_not_see_user_a_tasks(client, make_task, second_user_header):
    make_task(title="A's task")
    b_header = second_user_header()

    response = client.get("/tasks", headers=b_header)

    assert response.json() == []


def test_user_a_get_their_own_task_returns_200(client, make_task):
    task = make_task()

    response = client.get(f"/tasks/{task['id']}")

    assert response.status_code == 200


def test_user_b_get_user_a_task_return_404(client, make_task, second_user_header):
    make_task(title="task 1")
    task = make_task(title="task 2")
    b_header = second_user_header()

    response = client.get(f"/tasks/{task['id']}", headers=b_header)

    assert response.status_code == 404


def test_user_a_counts_and_get_sum_of_a_task(client, make_task, second_user_header):
    make_task(title="A's task")
    b_header = second_user_header()
    a_header = client.headers.pop("Authorization", None)
    client.headers.update(b_header)
    make_task(title="B's task")

    data = client.get("/tasks", headers={"Authorization": a_header}).json()

    assert len(data) == 1
    assert data[0]["title"] == "A's task"
