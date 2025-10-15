import os
import json
from datetime import datetime
from pathlib import Path
import re
from collections import Counter
import requests
from urllib.parse import quote_plus
import ast
import operator

# Optional AI integrations
try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

class EnhancedIntelligence:
    def __init__(self, callback=None, google_api_key=None, google_cse_id=None):
        """
        Initialize Enhanced AI Intelligence with Google API integration
        :param callback: Function for status updates
        :param google_api_key: Google API key for Custom Search
        :param google_cse_id: Google Custom Search Engine ID
        """
        self.callback = callback
        self.conversation_history = []
        self.user_preferences = {}
        self.context_memory = {}
        self.session_start = datetime.now()
        self.query_cache = {}  # Cache for repeated queries
        
        # Google API configuration
        self.google_api_key = google_api_key or os.getenv('GOOGLE_API_KEY')
        self.google_cse_id = google_cse_id or os.getenv('GOOGLE_CSE_ID')
        
        # Knowledge base
        self.knowledge_base = self._load_knowledge_base()
        
        # Enhanced command patterns
        self.command_patterns = {
            'greeting': r'\b(hello|hi|hey|greetings|good morning|good afternoon|good evening)\b',
            'farewell': r'\b(bye|goodbye|see you|farewell|exit|quit)\b',
            'help': r'\b(help|assist|support|guide)\b',
            'time': r'\b(time|clock|what time)\b',
            'date': r'\b(date|today|what day)\b',
            'weather': r'\b(weather|temperature|forecast|climate)\b',
            'search': r'\b(search|google|find|look for|locate)\b',
            'web_search': r'\b(google|search web|search online|look up online)\b',
            'open': r'\b(open|launch|start|run)\b',
            'close': r'\b(close|exit|quit|stop)\b',
            'calculate': r'\b(calculate|compute|math|solve|what is \d+)\b',
            'remember': r'\b(remember|save|store|note)\b',
            'recall': r'\b(recall|what did i|remind me|what was)\b',
            'file': r'\b(file|document|folder|directory)\b',
            'news': r'\b(news|latest|current events|headlines)\b',
            'definition': r'\b(define|definition|what is|what does|meaning of)\b',
            'translate': r'\b(translate|translation|how do you say)\b',
            'fact': r'\b(fact|tell me about|information about|who is|what is)\b',
        }
        
        # Initialize NLP
        self.sentiment_analyzer = None
        self._initialize_nlp()
        
        self._update_status("✓ Enhanced Intelligence system initialized", "success")
        if self.google_api_key:
            self._update_status("✓ Google Search API enabled", "success")
        else:
            self._update_status("⚠ Google API key not set (limited search)", "warning")

    def _update_status(self, message, status_type="info"):
        """Send status updates"""
        print(message)
        if self.callback:
            self.callback(message, status_type)

    def _initialize_nlp(self):
        """Initialize NLP models"""
        if HAS_TRANSFORMERS:
            try:
                self.sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
                self._update_status("✓ Sentiment analysis enabled", "success")
            except Exception as e:
                self._update_status(f"⚠ Sentiment analysis unavailable: {e}", "warning")

    def _load_knowledge_base(self):
        """Load knowledge base"""
        kb_file = "knowledge_base.json"
        if os.path.exists(kb_file):
            try:
                with open(kb_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self._update_status(f"⚠ Could not load knowledge base: {e}", "warning")
        
        return {
            "capabilities": [
                "Voice recognition and commands",
                "Google web search and research",
                "Question answering with online sources",
                "Real-time news and information",
                "File and folder management",
                "System controls",
                "Advanced calculations",
                "Translation and definitions",
                "Conversation with context memory"
            ],
            "applications": {
                "notepad": "notepad.exe",
                "calculator": "calc.exe",
                "paint": "mspaint.exe",
                "chrome": "chrome.exe",
                "firefox": "firefox.exe",
                "explorer": "explorer.exe"
            },
            "common_paths": {
                "desktop": os.path.expanduser("~/Desktop"),
                "documents": os.path.expanduser("~/Documents"),
                "downloads": os.path.expanduser("~/Downloads"),
                "pictures": os.path.expanduser("~/Pictures"),
                "music": os.path.expanduser("~/Music"),
                "videos": os.path.expanduser("~/Videos")
            }
        }

    # ============ GOOGLE API INTEGRATION ============
    
    def google_search(self, query, num_results=5):
        """
        Perform Google Custom Search
        Free tier: 100 queries/day
        Setup: https://developers.google.com/custom-search/v1/overview
        """
        if not self.google_api_key or not self.google_cse_id:
            return self._fallback_search(query)
        
        # Check cache
        cache_key = f"search_{query}"
        if cache_key in self.query_cache:
            self._update_status("✓ Using cached search results", "info")
            return self.query_cache[cache_key]
        
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': self.google_cse_id,
                'q': query,
                'num': num_results
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            if 'items' in data:
                for item in data['items']:
                    results.append({
                        'title': item.get('title', ''),
                        'link': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'displayLink': item.get('displayLink', '')
                    })
                
                # Cache results
                self.query_cache[cache_key] = results
                self._update_status(f"✓ Found {len(results)} search results", "success")
                return results
            
            return []
            
        except requests.exceptions.RequestException as e:
            self._update_status(f"✗ Google Search error: {e}", "error")
            return self._fallback_search(query)
        except Exception as e:
            self._update_status(f"✗ Unexpected error: {e}", "error")
            return []

    def _fallback_search(self, query):
        """
        Fallback search using DuckDuckGo Instant Answer API (Free, no key needed)
        """
        try:
            url = f"https://api.duckduckgo.com/?q={quote_plus(query)}&format=json"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            # Abstract (summary answer)
            if data.get('Abstract'):
                results.append({
                    'title': data.get('Heading', 'Answer'),
                    'link': data.get('AbstractURL', ''),
                    'snippet': data.get('Abstract', ''),
                    'displayLink': 'DuckDuckGo'
                })
            
            # Related topics
            for topic in data.get('RelatedTopics', [])[:3]:
                if isinstance(topic, dict) and 'Text' in topic:
                    results.append({
                        'title': topic.get('Text', '')[:100],
                        'link': topic.get('FirstURL', ''),
                        'snippet': topic.get('Text', ''),
                        'displayLink': 'DuckDuckGo'
                    })
            
            if results:
                self._update_status("✓ Using DuckDuckGo search (fallback)", "info")
            return results
            
        except Exception as e:
            self._update_status(f"✗ Fallback search failed: {e}", "error")
            return []

    def get_wikipedia_summary(self, query):
        """
        Get Wikipedia summary (Free API, no key needed)
        """
        try:
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote_plus(query)}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('extract'):
                return {
                    'title': data.get('title', ''),
                    'summary': data.get('extract', ''),
                    'url': data.get('content_urls', {}).get('desktop', {}).get('page', ''),
                    'thumbnail': data.get('thumbnail', {}).get('source', '')
                }
            
            return None
            
        except Exception as e:
            self._update_status(f"⚠ Wikipedia lookup failed: {e}", "warning")
            return None

    def get_news(self, topic="general", country="us"):
        """
        Get latest news using NewsAPI (Free tier: 100 requests/day)
        Get API key from: https://newsapi.org/
        Alternative: Use RSS feeds (completely free)
        """
        # Using RSS feed as free alternative
        try:
            # Google News RSS (free, no key needed)
            url = f"https://news.google.com/rss/search?q={quote_plus(topic)}&hl=en-{country.upper()}&gl={country.upper()}&ceid={country.upper()}:en"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Parse RSS (simple text extraction)
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            news_items = []
            for item in root.findall('.//item')[:5]:
                title = item.find('title')
                link = item.find('link')
                pub_date = item.find('pubDate')
                
                if title is not None:
                    news_items.append({
                        'title': title.text,
                        'link': link.text if link is not None else '',
                        'published': pub_date.text if pub_date is not None else ''
                    })
            
            self._update_status(f"✓ Retrieved {len(news_items)} news articles", "success")
            return news_items
            
        except Exception as e:
            self._update_status(f"✗ News retrieval failed: {e}", "error")
            return []

    def google_translate_free(self, text, target_lang='es', source_lang='auto'):
        """
        Free translation using Google Translate (unofficial API)
        For official API: https://cloud.google.com/translate
        """
        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                'client': 'gtx',
                'sl': source_lang,
                'tl': target_lang,
                'dt': 't',
                'q': text
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            translation = ''.join([item[0] for item in result[0]])
            
            return {
                'original': text,
                'translation': translation,
                'source_lang': source_lang,
                'target_lang': target_lang
            }
            
        except Exception as e:
            self._update_status(f"✗ Translation failed: {e}", "error")
            return None

    # ============ ENHANCED RESPONSE METHODS ============

    def respond_to_query(self, query):
        """Main query response method with enhanced capabilities"""
        if not query or not query.strip():
            return "I didn't catch that. Could you repeat?"
        
        query = query.strip()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Analyze sentiment
        sentiment = self._analyze_sentiment(query)
        
        # Detect intent
        intent = self._detect_intent(query)
        
        # Generate response
        response = self._generate_enhanced_response(query, intent, sentiment)
        
        # Store in history
        self.conversation_history.append({
            'timestamp': timestamp,
            'query': query,
            'response': response,
            'intent': intent,
            'sentiment': sentiment
        })
        
        return response

    def _analyze_sentiment(self, text):
        """Analyze sentiment"""
        if self.sentiment_analyzer:
            try:
                result = self.sentiment_analyzer(text[:512])[0]
                return {'label': result['label'], 'score': result['score']}
            except:
                return {'label': 'NEUTRAL', 'score': 0.5}
        return {'label': 'NEUTRAL', 'score': 0.5}

    def _detect_intent(self, query):
        """Detect intent with fuzzy matching"""
        query_lower = query.lower()
        
        # Check patterns
        for intent, pattern in self.command_patterns.items():
            if re.search(pattern, query_lower):
                return intent
        
        # Question detection
        if query.strip().endswith('?'):
            if 'who' in query_lower or 'what' in query_lower or 'when' in query_lower:
                return 'fact'
            return 'question'
        
        return 'general'

    def _generate_enhanced_response(self, query, intent, sentiment):
        """Generate intelligent responses with Google API integration"""
        query_lower = query.lower()
        
        # Greetings
        if intent == 'greeting':
            return self._greeting_response()
        
        # Farewells
        elif intent == 'farewell':
            return self._farewell_response()
        
        # Help
        elif intent == 'help':
            return self._help_response()
        
        # Time
        elif intent == 'time':
            return f"The current time is {datetime.now().strftime('%I:%M %p')}."
        
        # Date
        elif intent == 'date':
            return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."
        
        # News
        elif intent == 'news':
            return self._news_response(query)
        
        # Web search
        elif intent == 'web_search' or intent == 'search':
            return self._web_search_response(query)
        
        # Fact/Information lookup
        elif intent == 'fact':
            return self._fact_response(query)
        
        # Definition
        elif intent == 'definition':
            return self._definition_response(query)
        
        # Translation
        elif intent == 'translate':
            return self._translate_response(query)
        
        # Calculate (improved security)
        elif intent == 'calculate':
            return self._safe_calculate_response(query)
        
        # Remember
        elif intent == 'remember':
            return self._remember_response(query)
        
        # Recall
        elif intent == 'recall':
            return self._recall_response(query)
        
        # File operations
        elif intent == 'file':
            return self._file_response(query)
        
        # Open/Close apps
        elif intent == 'open':
            return self._open_response(query)
        elif intent == 'close':
            return self._close_response(query)
        
        # Weather
        elif intent == 'weather':
            return self._weather_response(query)
        
        # General
        else:
            return self._intelligent_general_response(query, sentiment)

    def _greeting_response(self):
        """Enhanced greeting"""
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 18:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        
        return f"{greeting}! I'm your enhanced AI assistant with Google search capabilities. How can I help you today?"

    def _farewell_response(self):
        """Farewell with session info"""
        duration = datetime.now() - self.session_start
        minutes = int(duration.total_seconds() / 60)
        
        if minutes > 0:
            return f"Goodbye! We've been chatting for {minutes} minutes. Have a great day!"
        return "Goodbye! Have a great day!"

    def _help_response(self):
        """Help response"""
        return (
            "I'm your Enhanced AI Assistant with:\n\n"
            "🔍 **Search & Research:**\n"
            "• Google web search\n"
            "• Wikipedia lookups\n"
            "• Latest news\n"
            "• Question answering\n\n"
            "🌐 **Language:**\n"
            "• Translations\n"
            "• Definitions\n\n"
            "💻 **System:**\n"
            "• File management\n"
            "• App control\n"
            "• Calculations\n\n"
            "🧠 **Memory:**\n"
            "• Remember information\n"
            "• Context awareness\n\n"
            "Just ask me anything!"
        )

    def _web_search_response(self, query):
        """Handle web search requests"""
        # Extract search term
        search_term = re.sub(r'\b(google|search|find|look for|look up)\b', '', query, flags=re.IGNORECASE).strip()
        
        if not search_term:
            return "What would you like me to search for?"
        
        results = self.google_search(search_term, num_results=3)
        
        if not results:
            return f"I couldn't find results for '{search_term}'. Please try rephrasing."
        
        response = f"🔍 Top search results for '{search_term}':\n\n"
        for i, result in enumerate(results, 1):
            response += f"{i}. **{result['title']}**\n"
            response += f"   {result['snippet'][:150]}...\n"
            response += f"   🔗 {result['link']}\n\n"
        
        return response

    def _fact_response(self, query):
        """Answer factual questions using Wikipedia and search"""
        # Extract topic
        topic = re.sub(r'\b(who is|what is|tell me about|information about)\b', '', query, flags=re.IGNORECASE).strip('? ')
        
        if not topic:
            return "What would you like to know about?"
        
        # Try Wikipedia first
        wiki_result = self.get_wikipedia_summary(topic)
        
        if wiki_result:
            response = f"📚 **{wiki_result['title']}**\n\n"
            response += f"{wiki_result['summary']}\n\n"
            response += f"🔗 Learn more: {wiki_result['url']}"
            return response
        
        # Fallback to search
        search_results = self.google_search(topic, num_results=1)
        
        if search_results:
            result = search_results[0]
            return f"ℹ️ {result['snippet']}\n\n🔗 Source: {result['link']}"
        
        return f"I couldn't find information about '{topic}'. Could you be more specific?"

    def _news_response(self, query):
        """Get latest news"""
        # Extract topic
        topic = re.sub(r'\b(news|latest|headlines|about)\b', '', query, flags=re.IGNORECASE).strip()
        
        if not topic:
            topic = "general"
        
        news = self.get_news(topic)
        
        if not news:
            return "I couldn't retrieve news at the moment. Please try again."
        
        response = f"📰 Latest news about '{topic}':\n\n"
        for i, item in enumerate(news, 1):
            response += f"{i}. {item['title']}\n"
            if item.get('published'):
                response += f"   📅 {item['published']}\n"
            response += f"   🔗 {item['link']}\n\n"
        
        return response

    def _definition_response(self, query):
        """Get definitions using dictionary API"""
        word = re.sub(r'\b(define|definition|meaning of|what does|what is)\b', '', query, flags=re.IGNORECASE).strip('? ')
        
        # Use Wikipedia as dictionary
        wiki_result = self.get_wikipedia_summary(word)
        
        if wiki_result:
            # Extract first sentence as definition
            definition = wiki_result['summary'].split('.')[0] + '.'
            return f"📖 **{word}**: {definition}"
        
        return f"I couldn't find a definition for '{word}'. Try asking 'what is {word}?' for a detailed explanation."

    def _translate_response(self, query):
        """Handle translation requests"""
        # Extract text to translate
        match = re.search(r'translate[:\s]+["\']?(.+?)["\']?\s+to\s+(\w+)', query, re.IGNORECASE)
        
        if not match:
            return "Please format your request like: 'Translate hello to Spanish'"
        
        text = match.group(1).strip()
        target_lang = match.group(2).lower()
        
        # Language code mapping
        lang_codes = {
            'spanish': 'es', 'french': 'fr', 'german': 'de', 'italian': 'it',
            'portuguese': 'pt', 'russian': 'ru', 'japanese': 'ja', 'chinese': 'zh',
            'arabic': 'ar', 'hindi': 'hi', 'korean': 'ko'
        }
        
        target_code = lang_codes.get(target_lang, target_lang)
        
        result = self.google_translate_free(text, target_lang=target_code)
        
        if result:
            return f"🌐 Translation ({target_lang}):\n\n**Original:** {result['original']}\n**Translation:** {result['translation']}"
        
        return "Translation failed. Please try again."

    def _safe_calculate_response(self, query):
        """Safe mathematical calculation using AST"""
        # Extract math expression
        math_expr = re.sub(r'\b(calculate|compute|what is|solve)\b', '', query, flags=re.IGNORECASE).strip('? ')
        
        try:
            # Clean expression
            math_expr = re.sub(r'[^0-9+\-*/().\s]', '', math_expr)
            
            # Parse and evaluate safely
            tree = ast.parse(math_expr, mode='eval')
            
            # Define safe operators
            operators = {
                ast.Add: operator.add,
                ast.Sub: operator.sub,
                ast.Mult: operator.mul,
                ast.Div: operator.truediv,
                ast.Pow: operator.pow,
                ast.USub: operator.neg
            }
            
            def eval_node(node):
                if isinstance(node, ast.Num):
                    return node.n
                elif isinstance(node, ast.BinOp):
                    return operators[type(node.op)](eval_node(node.left), eval_node(node.right))
                elif isinstance(node, ast.UnaryOp):
                    return operators[type(node.op)](eval_node(node.operand))
                else:
                    raise ValueError("Unsupported operation")
            
            result = eval_node(tree.body)
            return f"🔢 The answer is: **{result}**"
            
        except Exception as e:
            return "I couldn't calculate that. Try something like: 'calculate 15 * 8 + 3'"

    def _weather_response(self, query):
        """Weather information (requires weather API)"""
        # Extract location
        location = re.sub(r'\b(weather|temperature|forecast|in|at)\b', '', query, flags=re.IGNORECASE).strip()
        
        if not location:
            location = "your area"
        
        # Free weather API: Open-Meteo (no key needed)
        return (f"For accurate weather in {location}, I recommend:\n"
                f"• Visit: https://weather.com\n"
                f"• Or say: 'search weather in {location}'")

    def _remember_response(self, query):
        """Store information"""
        to_remember = re.sub(r'\b(remember|save|store|note)\b', '', query, flags=re.IGNORECASE).strip()
        
        if to_remember:
            key = f"memory_{len(self.context_memory)}"
            self.context_memory[key] = {
                'content': to_remember,
                'timestamp': datetime.now().isoformat()
            }
            return f"✅ Remembered: '{to_remember}'"
        
        return "What should I remember?"

    def _recall_response(self, query):
        """Recall stored information"""
        if not self.context_memory:
            return "I don't have any memories yet. Tell me something to remember!"
        
        # Search memories
        query_lower = query.lower()
        matches = []
        
        for key, memory in self.context_memory.items():
            if key.startswith('memory_'):
                content = memory['content'].lower()
                if any(word in content for word in query_lower.split()):
                    matches.append(memory['content'])
        
        if matches:
            return f"💭 I remember: {matches[0]}"
        
        # Show recent memories
        recent = [m for k, m in self.context_memory.items() if k.startswith('memory_')][-3:]
        if recent:
            memories = "\n• ".join([m['content'] for m in recent])
            return f"Recent memories:\n• {memories}"
        
        return "I couldn't find that memory."

    def _file_response(self, query):
        """File operations"""
        return "I can help with files. Would you like to open a folder or search for files?"

    def _open_response(self, query):
        """Open applications"""
        app_name = re.sub(r'\b(open|launch|start|run)\b', '', query, flags=re.IGNORECASE).strip()
        
        apps = self.knowledge_base.get("applications", {})
        for app, path in apps.items():
            if app in app_name.lower():
                return f"Opening {app}... (Path: {path})"
        
        return f"I'll try to open {app_name}"

    def _close_response(self, query):
        """Close applications"""
        app_name = re.sub(r'\b(close|exit|quit|stop)\b', '', query, flags=re.IGNORECASE).strip()
        return f"Closing {app_name}..."

    def _intelligent_general_response(self, query, sentiment):
        """Intelligent general response with search fallback"""
        # If it seems like a question, search for it
        if '?' in query or len(query.split()) > 5:
            results = self.google_search(query, num_results=1)
            if results:
                result = results[0]
                return f"{result['snippet']}\n\n🔗 Source: {result['displayLink']}"
        
        # React to sentiment
        if sentiment['label'] == 'NEGATIVE' and sentiment['score'] > 0.7:
            return "I sense you might be frustrated. How can I help make things better?"
        
        return "I'm here to help! You can ask me to search, answer questions, control your system, or just chat."


# ============ EXAMPLE USAGE ============

if __name__ == "__main__":
    print("=== Enhanced AI Intelligence with Google APIs ===\n")
    print("Setup Instructions:")
    print("1. Get Google Custom Search API key: https://developers.google.com/custom-search")
    print("2. Set environment variables:")
    print("   export GOOGLE_API_KEY='your_api_key'")
    print("   export GOOGLE_CSE_ID='your_cse_id'")
    print("\nNote: System works without API keys using free alternatives!\n")
    
    # Initialize (will use fallback search if no API key)
    ai = EnhancedIntelligence()
    
    # Test queries
    test_queries = [
        "Hello!",
        "What can you do?",
        "Search for Python programming tutorials",
        "Who is Albert Einstein?",
        "What's the latest news about technology?",
        "Define artificial intelligence",
        "Translate hello to Spanish",
        "Calculate 156 * 23 + 45",
        "Remember my birthday is March 15",
        "What time is it?",
        "Goodbye!"
    ]
    
    print("\n=== Testing Enhanced Features ===\n")
    for query in test_queries:
        print(f"User: {query}")
        response = ai.respond_to_query(query)
        print(f"AI: {response}\n")
        print("-" * 80 + "\n")