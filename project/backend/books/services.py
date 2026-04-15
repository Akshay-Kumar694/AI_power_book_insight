import os
import re
import json
import requests
from typing import List, Optional, Dict
from bs4 import BeautifulSoup
from django.conf import settings
from .models import Book, BookChunk
from .vector_store import VectorStore

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.common.exceptions import WebDriverException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    TRANSFORMER_AVAILABLE = True
except ImportError:
    TRANSFORMER_AVAILABLE = False

class BookProcessingService:
    def __init__(self):
        self.vector_store = VectorStore()
        self.embed_model = self._load_embedding_model()
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY

    def _load_embedding_model(self):
        if TRANSFORMER_AVAILABLE:
            return SentenceTransformer('all-MiniLM-L6-v2')
        return None

    def collect_and_process(self, query: str) -> Book:
        book_data = self._scrape_book_data(query)
        book, created = Book.objects.get_or_create(url=book_data.get('url') or '', defaults=book_data)
        if not created:
            for key, value in book_data.items():
                setattr(book, key, value)
        self._generate_book_insights(book)
        self._build_chunks(book)
        book.save()
        return book

    def _scrape_book_data(self, query: str) -> Dict:
        if query.startswith('http'):
            return self._scrape_openlibrary_by_url(query)
        return self._search_openlibrary(query)

    def _search_openlibrary(self, title_or_author: str) -> Dict:
        if SELENIUM_AVAILABLE:
            scraped = self._search_openlibrary_selenium(title_or_author)
            if scraped:
                return scraped

        url = f'https://openlibrary.org/search.json?q={requests.utils.quote(title_or_author)}'
        response = requests.get(url, timeout=15)
        data = response.json()
        if not data.get('docs'):
            return {'title': title_or_author, 'author': '', 'description': '', 'rating': '', 'url': ''}
        first = data['docs'][0]
        title = first.get('title', title_or_author)
        author = first.get('author_name', [''])[0]
        work_key = first.get('key', '')
        book_url = f'https://openlibrary.org{work_key}' if work_key else ''
        description = self._scrape_openlibrary_description(book_url)
        rating = str(first.get('edition_count', ''))
        return {'title': title, 'author': author, 'description': description, 'rating': rating, 'url': book_url}

    def _search_openlibrary_selenium(self, title_or_author: str) -> Optional[Dict]:
        options = Options()
        options.add_argument('--headless=new')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        try:
            driver = webdriver.Chrome(options=options)
        except WebDriverException:
            return None

        try:
            search_url = f'https://openlibrary.org/search?q={requests.utils.quote(title_or_author)}'
            driver.get(search_url)
            driver.implicitly_wait(5)
            first_item = driver.find_element(By.CSS_SELECTOR, 'li.searchResultItem a.results')
            link = first_item.get_attribute('href')
            title = first_item.text or title_or_author
            author = ''
            try:
                author = driver.find_element(By.CSS_SELECTOR, 'li.searchResultItem .bookauthor').text
            except Exception:
                pass
            description = self._scrape_openlibrary_description(link)
            return {'title': title, 'author': author, 'description': description, 'rating': '', 'url': link}
        except Exception:
            return None
        finally:
            driver.quit()

    def _scrape_openlibrary_description(self, url: str) -> str:
        if not url:
            return ''
        response = requests.get(url, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        intro = soup.select_one('.work-description') or soup.select_one('.edition-description')
        if intro:
            return intro.get_text(separator=' ', strip=True)
        return ''

    def _scrape_openlibrary_by_url(self, url: str) -> Dict:
        response = requests.get(url, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.select_one('h1')
        author_node = soup.select_one('.author a')
        title_text = title.get_text(strip=True) if title else url
        author = author_node.get_text(strip=True) if author_node else ''
        description = self._scrape_openlibrary_description(url)
        return {'title': title_text, 'author': author, 'description': description, 'rating': '', 'url': url}

    def _generate_book_insights(self, book: Book):
        book.summary = self._generate_summary(book)
        book.genre = self._classify_genre(book)
        book.recommendation_logic = self._compute_recommendations(book)

    def _generate_summary(self, book: Book) -> str:
        if book.description:
            return f"{book.title} by {book.author}: {book.description[:280]}..."
        return f"{book.title} is a book by {book.author}. No description is available."

    def _classify_genre(self, book: Book) -> str:
        text = (book.description or '') + ' ' + book.title
        keywords = {
            'Fantasy': ['magic', 'dragon', 'kingdom', 'sorcerer'],
            'Science Fiction': ['space', 'robot', 'future', 'planet', 'galaxy'],
            'Romance': ['love', 'romantic', 'relationship', 'heart'],
            'Thriller': ['murder', 'escape', 'detective', 'mystery', 'crime'],
            'Nonfiction': ['history', 'biography', 'guide', 'manual', 'true story'],
        }
        for genre, terms in keywords.items():
            if any(term in text.lower() for term in terms):
                return genre
        return 'General Fiction'

    def _compute_recommendations(self, book: Book) -> str:
        if book.genre:
            return f"If you like {book.genre} books, you'll probably enjoy another title with rich characters and intelligent pacing." 
        return 'If you like compelling storytelling, try another best-selling title with a strong narrative arc.'

    def _build_chunks(self, book: Book):
        BookChunk.objects.filter(book=book).delete()
        chunks = self._chunk_text(book.description or book.summary or book.title)
        ids, texts, metadatas = [], [], []
        for idx, chunk in enumerate(chunks):
            chunk_model = BookChunk.objects.create(book=book, text=chunk, metadata={'chunk_index': idx})
            ids.append(f'book_{book.id}_chunk_{chunk_model.id}')
            texts.append(chunk)
            metadatas.append({'book_id': book.id, 'title': book.title, 'chunk_index': idx})
        if ids:
            self.vector_store.delete_book(book.id)
            self.vector_store.upsert_chunks(ids=ids, texts=texts, metadatas=metadatas)

    def _chunk_text(self, text: str, chunk_size: int = 300, overlap: int = 50) -> List[str]:
        words = text.split()
        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = ' '.join(words[start:end])
            chunks.append(chunk)
            if end == len(words):
                break
            start = end - overlap
        return chunks or [text]

    def answer_question(self, question: str, book_id: Optional[int] = None) -> Dict:
        prompt_context = self._retrieve_relevant_context(question, book_id=book_id)
        answer = self._generate_answer(question, prompt_context)
        return {
            'question': question,
            'answer': answer,
            'sources': prompt_context.get('sources', []),
        }

    def _retrieve_relevant_context(self, question: str, book_id: Optional[int] = None) -> Dict:
        result = self.vector_store.query(question, n_results=5)
        documents = []
        sources = []
        for doc_text, metadata in zip(result['documents'][0], result['metadatas'][0]):
            if book_id and metadata.get('book_id') != book_id:
                continue
            documents.append(doc_text)
            sources.append({'book_id': metadata.get('book_id'), 'chunk_index': metadata.get('chunk_index')})
        return {'context': '\n\n'.join(documents), 'sources': sources}

    def _generate_answer(self, question: str, prompt_context: Dict) -> str:
        context = prompt_context.get('context', '')
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            return self._generate_answer_openai(question, context)
        if self.embed_model:
            return f"Answer based on available description and context. Context length: {len(context)} characters."
        return 'AI answer service is not configured. Set OPENAI_API_KEY or install transformer support.'

    def _generate_answer_openai(self, question: str, context: str) -> str:
        prompt = (
            'Use the context below to answer the question. Cite the source book chunk indices when possible.\n\n'
            f'Context:\n{context}\n\nQuestion: {question}\nAnswer:'
        )
        response = openai.ChatCompletion.create(
            model='gpt-3.5-turbo',
            messages=[{'role': 'user', 'content': prompt}],
            temperature=0.2,
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()

    def recommend_related_books(self, book: Book) -> List[Book]:
        filters = {'genre': book.genre} if book.genre else {}
        return Book.objects.filter(**filters).exclude(pk=book.pk)[:5]
