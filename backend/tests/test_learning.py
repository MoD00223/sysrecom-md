from test_api import client


def test_curriculum_is_complete_and_quiz_persists(client):
    chapters = client.get('/learning/chapters').json()
    assert len(chapters) == 14
    assert all(chapter['summary'] and chapter['progress']['percent'] == 0 for chapter in chapters)
    detail = client.get('/learning/chapters/' + chapters[0]['slug']).json()
    assert detail['theory'] and detail['python_code'] and detail['lab']['steps'] and len(detail['quiz']) >= 3
    result = client.post('/learning/chapters/' + detail['id'] + '/quiz', json={'answers': {question['id']: 0 for question in detail['quiz']}})
    assert result.status_code == 200
    assert result.json()['max_score'] == len(detail['quiz'])
    assert client.get('/learning/progress').json()['quiz_history']


def test_library_has_verifiable_sources(client):
    resources = client.get('/learning/library').json()
    assert len(resources) >= 8
    assert all(row['url'].startswith('https://') and row['source'] for row in resources)
