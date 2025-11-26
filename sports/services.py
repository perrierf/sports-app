import requests
import random
import datetime

class SportsDataService:
    SPORTSDB_BASE = "https://www.thesportsdb.com/api/v1/json/3"
    
    # NewsAPI endpoints
    NEWSAPI_HEADLINES = "https://newsapi.org/v2/top-headlines"
    NEWSAPI_EVERYTHING = "https://newsapi.org/v2/everything"
    
    # ---------------------------------------------------------
    # ACTION REQUIRED: PASTE YOUR REAL API KEY INSIDE THE QUOTES
    # Example: NEWSAPI_KEY = "a1b2c3d4e5f6..."
    # ---------------------------------------------------------
    NEWSAPI_KEY = "70e72090641b4199b25fe4f86adc19d6" 

    def _search_team(self, query):
        """Helper to find a team ID and League ID from a query string"""
        if not query: return None
        try:
            url = f"{self.SPORTSDB_BASE}/searchteams.php"
            params = {'t': query}
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            if data and data.get('teams'):
                return data['teams'][0] # Return first match
        except:
            pass
        return None

    def get_top_news(self, category='sports', query=None):
        # Debug: Print key status
        print(f"DEBUG: Current Key: {self.NEWSAPI_KEY[:5]}... Length: {len(self.NEWSAPI_KEY)}")

        if self.NEWSAPI_KEY == "YOUR_NEWSAPI_KEY_HERE":
            print("DEBUG: Using Mock News because API Key is still default.")
            return self._get_mock_news()

        # LOGIC CHANGE: Use 'everything' endpoint for searches to get better results
        # Use 'top-headlines' for the default homepage view
        if query:
            url = self.NEWSAPI_EVERYTHING
            params = {
                'apiKey': self.NEWSAPI_KEY,
                'q': query,
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': 9  # Fetch a few more for search results
            }
        else:
            url = self.NEWSAPI_HEADLINES
            params = {
                'apiKey': self.NEWSAPI_KEY,
                'country': 'us',
                'category': category,
                'pageSize': 6
            }
            
        try:
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            if data.get('status') != 'ok':
                print(f"DEBUG: NewsAPI Error: {data.get('message')}")
                return self._get_mock_news()
            
            articles = []
            for item in data.get('articles', []):
                if item['title'] == '[Removed]': continue
                
                # Robust image handling
                image_url = item['urlToImage']
                if not image_url:
                    image_url = "https://images.unsplash.com/photo-1546519638-68e109498ffc?auto=format&fit=crop&q=80"
                
                articles.append({
                    'title': item['title'],
                    'summary': item['description'] or "",
                    'image': image_url,
                    'category': category.capitalize(),
                    'time': item['publishedAt'][:10],
                    'url': item['url']
                })
            
            # Only return mock data if the list is empty AND it wasn't a specific user search
            # If user searches for "Xyz" and finds nothing, we should probably return empty list (handled in view)
            # But for safety, we return mock if empty so the UI doesn't break
            return articles if articles else self._get_mock_news()

        except Exception as e:
            print(f"DEBUG: Exception in News API: {e}")
            return self._get_mock_news()

    def get_schedule(self, query=None):
        try:
            events = []
            # If query exists, try to find the specific team first
            if query:
                team_data = self._search_team(query)
                if team_data:
                    team_id = team_data['idTeam']
                    # Fetch next 5 events for specific team
                    url = f"{self.SPORTSDB_BASE}/eventsnext.php?id={team_id}"
                    response = requests.get(url, timeout=5)
                    data = response.json()
                    if data and data.get('events'):
                        for e in data['events']:
                            events.append({
                                'match': e['strEvent'],
                                'time': e['strTime'][:5] if e.get('strTime') else 'TBD',
                                'sport': e.get('strSport', 'Sport'),
                                'channel': e.get('strChannel', 'TBD') or 'TBD'
                            })

            # If we found specific events, return them
            if events:
                return events

            # DEFAULT FALLBACK: NBA Schedule (4387)
            # We use this if no query provided OR if query returned no team/events
            url = f"{self.SPORTSDB_BASE}/eventsnextleague.php?id=4387" 
            response = requests.get(url, timeout=5)
            data = response.json()
            if data and data.get('events'):
                for e in data['events'][:5]:
                    events.append({
                        'match': e['strEvent'],
                        'time': e['strTime'][:5],
                        'sport': "NBA",
                        'channel': "TBD"
                    })
            return events if events else self._get_mock_schedule()
        except:
            return self._get_mock_schedule()

    def get_standings(self, query=None):
        """
        Fetches standings. 
        If query provided, tries to find that team's league.
        Otherwise defaults to NBA.
        """
        league_id = '4387' # Default NBA
        
        # 1. Resolve League ID from Query
        if query:
            team_data = self._search_team(query)
            if team_data and team_data.get('idLeague'):
                league_id = team_data['idLeague']

        # 2. Fetch Table (Try current season, then previous)
        current_season = '2024-2025'
        prev_season = '2023-2024'
        
        def fetch_season(season):
            url = f"{self.SPORTSDB_BASE}/lookuptable.php?l={league_id}&s={season}"
            resp = requests.get(url, timeout=5)
            return resp.json()

        try:
            # Attempt 1: Current Season
            data = fetch_season(current_season)
            
            # Attempt 2: Fallback to previous season if table is empty
            if not data or not data.get('table'):
                print(f"DEBUG: No standings for {current_season}, trying {prev_season}")
                data = fetch_season(prev_season)

            standings = []
            if data and data.get('table'):
                for team in data['table'][:10]:
                    standings.append({
                        'rank': team['intRank'],
                        'team': team['strTeam'],
                        'w': team['intWin'],
                        'l': team['intLoss']
                    })
            return standings if standings else self._get_mock_standings()
        except Exception as e:
            print(f"DEBUG: Standings Error: {e}")
            return self._get_mock_standings()

    def _get_mock_news(self):
        return [
            {"title": "Note: Real News Requires API Key", "category": "System", "image": "https://images.unsplash.com/photo-1504711434969-e33886168f5c", "time": "Now", "summary": "To see real news, get a free key from NewsAPI.org and add it to sports/services.py. Showing mock data for now.", "url": "#"},
            {"title": "Championship Finals: The Underdogs Take It All", "category": "Basketball", "image": "https://images.unsplash.com/photo-1546519638-68e109498ffc", "time": "2h ago", "summary": "In a stunning upset, the city's beloved underdogs defeated the reigning champions 102-98 in Game 7.", "url": "#"},
            {"title": "Transfer Market: Star Striker Moves to Madrid", "category": "Soccer", "image": "https://images.unsplash.com/photo-1508098682722-e99c43a406b2", "time": "4h ago", "summary": "The record-breaking deal has been finalized this morning, shifting the balance of power in the league.", "url": "#"}
        ]

    def _get_mock_schedule(self):
        return [
            {"time": "19:00", "sport": "NBA", "match": "Lakers vs Warriors", "channel": "ESPN"},
            {"time": "20:30", "sport": "NFL", "match": "Chiefs vs Bills", "channel": "NBC"},
            {"time": "21:00", "sport": "UCL", "match": "Man City vs Real Madrid", "channel": "CBS"},
        ]
        
    def _get_mock_standings(self):
        return [
            {"rank": 1, "team": "Celtics", "w": 50, "l": 12},
            {"rank": 2, "team": "Nuggets", "w": 48, "l": 14},
            {"rank": 3, "team": "Bucks", "w": 45, "l": 17},
            {"rank": 4, "team": "Clippers", "w": 42, "l": 20},
            {"rank": 5, "team": "Suns", "w": 39, "l": 23},
        ]
