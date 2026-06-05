import sys

file_path = r'C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\models.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

br_standings_logic = """
    def get_br_standings(self):
        \"\"\"Returns a list of dicts with team/user and their total BR points, kills, WWCDs\"\"\"
        standings = {}
        for match in self.br_matches:
            for score in match.scores:
                key = score.team_id if self.type != 'solo' else score.user_id
                if not key: continue
                if key not in standings:
                    standings[key] = {
                        'team': score.team,
                        'user': score.user,
                        'matches_played': 0,
                        'kills': 0,
                        'placement_points': 0,
                        'total_points': 0,
                        'wwcd': 0
                    }
                
                s = standings[key]
                if match.status == 'finished':
                    s['matches_played'] += 1
                    s['kills'] += (score.kills or 0)
                    s['placement_points'] += (score.placement_points or 0)
                    s['total_points'] += (score.total_points or 0)
                    if score.placement == 1:
                        s['wwcd'] += 1
                        
        # Sort by total points, then WWCD, then kills
        sorted_standings = sorted(standings.values(), key=lambda x: (x['total_points'], x['wwcd'], x['kills']), reverse=True)
        return sorted_standings
"""

if 'def get_br_standings' not in content:
    content = content.replace('def get_group_standings(self):', br_standings_logic + '\n    def get_group_standings(self):')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("models.py patched with get_br_standings")
