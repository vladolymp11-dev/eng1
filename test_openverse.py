import requests

r = requests.get('https://api.openverse.org/v1/images/', params={'q': 'apple', 'license': 'cc0,cc-by,cc-by-sa', 'page_size': 1}, timeout=10)
print('Status:', r.status_code)
data = r.json()
print('Results:', len(data.get('results', [])))
if data.get('results'):
    print('First URL:', data['results'][0].get('url', '')[:100])