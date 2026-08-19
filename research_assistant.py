import os
import json
import re
import urllib
import urllib.request
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from datetime import datetime
from letta_client import Letta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize the Letta client
# client = Letta(base_url="http://localhost:8283")

# Read secrets/config from environment
LETTA_API_KEY = os.getenv("LETTA_API_KEY")

# Initialize the Letta Cloud client
client = Letta(
    token=LETTA_API_KEY,   # your API key
    project=os.getenv("LETTA_PROJECT", "default-project"),  # defaults if not set
)

# Define the Letta agent ID
# LETTA_AGENT_ID = "agent-41d8db3b-8fa3-4f4c-8a53-bddcc0772547"
# Define the Letta agent ID (store in env for safety if you prefer)
LETTA_AGENT_ID = os.getenv(
    "LETTA_AGENT_ID",
    "agent-41d8db3b-8fa3-4f4c-8a53-bddcc0772547"  # fallback to your current id
)

# Store conversation memory
CONVERSATION_MEMORY = []
# Store arxiv results globally
ARXIV_RESULTS = []

def letta_insights(prompt):
    """Send a prompt to the Letta agent and return the response."""
    try:
        # Add conversation memory to provide context
        memory_context = ""
        if CONVERSATION_MEMORY:
            memory_context = "Previous conversation context:\n"
            for i, (user_msg, assistant_msg) in enumerate(CONVERSATION_MEMORY[-5:]):  # Last 5 exchanges
                memory_context += f"User: {user_msg}\n"
                memory_context += f"Assistant: {assistant_msg}\n"
            memory_context += "\n"
        
        # Combine memory with the current prompt
        full_prompt = f"{memory_context}Current request: {prompt}"
        
        response = client.agents.messages.create(
            agent_id=LETTA_AGENT_ID,
            messages=[{"role": "user", "content": full_prompt}]
        )
        formatted_response = ""
        for message in response.messages:
            role = getattr(message, "role", "assistant").capitalize()
            content = getattr(message, "content", None)
            if isinstance(content, list):
                for item in content:
                    if hasattr(item, "text"):
                        formatted_response += item.text.strip()
            elif isinstance(content, str):
                # Filter out raw JSON representations of Letta internal tool calls like {"request_heartbeat": false}
                if content.strip().startswith("{") and "request_heartbeat" in content:
                     continue
                formatted_response += content.strip()
                
        # Common artifact scrubbing if Letta strings it together
        formatted_response = formatted_response.replace(",'request_heartbeat':false}", "")
        formatted_response = formatted_response.replace(",\"request_heartbeat\":false}", "")
        formatted_response = formatted_response.replace("{'request_heartbeat': false}", "")
        formatted_response = formatted_response.replace("{\"request_heartbeat\": false}", "")
        
        return formatted_response.strip()
    except Exception as e:
        print(f"Error with Letta API: {e}")
        return "I'm having trouble processing that request."

class ResearchDatabase:
    """Manages research papers, notes and summaries."""
    
    def __init__(self, storage_file: str = "research_db.json"):
        self.storage_file = storage_file
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        """Load research data from the storage file."""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                return {"papers": [], "notes": [], "topics": []}
        return {"papers": [], "notes": [], "topics": []}
    
    def _save_data(self) -> None:
        """Save research data to the storage file."""
        with open(self.storage_file, "w") as file:
            json.dump(self.data, file, indent=2)
    
    def add_paper(self, title: str, authors: List[str], url: str, 
                 abstract: str, year: int, tags: List[str]) -> Dict[str, Any]:
        """Add a new research paper."""
        paper_id = len(self.data["papers"]) + 1
        paper = {
            "id": paper_id,
            "title": title,
            "authors": authors,
            "url": url,
            "abstract": abstract,
            "year": year,
            "tags": tags,
            "added_at": datetime.now().isoformat(),
            "notes": []
        }
        self.data["papers"].append(paper)
        
        # Update topics/tags
        for tag in tags:
            if tag not in self.data["topics"]:
                self.data["topics"].append(tag)
        
        self._save_data()
        return paper
    
    def add_note(self, paper_id: int, content: str, tags: List[str] = None) -> Dict[str, Any]:
        """Add a note to a paper."""
        if tags is None:
            tags = []
        
        note_id = len(self.data["notes"]) + 1
        note = {
            "id": note_id,
            "paper_id": paper_id,
            "content": content,
            "tags": tags,
            "created_at": datetime.now().isoformat()
        }
        
        self.data["notes"].append(note)
        
        # Add note reference to the paper
        for paper in self.data["papers"]:
            if paper["id"] == paper_id:
                if "notes" not in paper:
                    paper["notes"] = []
                paper["notes"].append(note_id)
                break
        
        # Update topics/tags
        for tag in tags:
            if tag not in self.data["topics"]:
                self.data["topics"].append(tag)
        
        self._save_data()
        return note
    
    def search_papers(self, query: str) -> List[Dict[str, Any]]:
        """Search for papers by title, abstract, or tags."""
        query = query.lower()
        results = []
        
        for paper in self.data["papers"]:
            if (query in paper["title"].lower() or
                query in paper["abstract"].lower() or
                any(query in tag.lower() for tag in paper["tags"])):
                results.append(paper)
        
        return results
    
    def get_paper(self, paper_id: int) -> Optional[Dict[str, Any]]:
        """Get a paper by ID."""
        for paper in self.data["papers"]:
            if paper["id"] == paper_id:
                return paper
        return None
    
    def get_paper_notes(self, paper_id: int) -> List[Dict[str, Any]]:
        """Get all notes for a paper."""
        return [note for note in self.data["notes"] if note["paper_id"] == paper_id]
    
    def get_topics(self) -> List[str]:
        """Get all topics/tags."""
        return self.data["topics"]
    
    def get_all_papers(self) -> List[Dict[str, Any]]:
        """Get all papers in the database."""
        return self.data["papers"]


class ResearchAssistant:
    """A conversational agent that assists with research management."""
    
    def __init__(self, research_db: ResearchDatabase):
        self.research_db = research_db
    
    def _detect_intent(self, message: str) -> str:
        """Detect the user's intent from their message."""
        # Special case for single digit responses (selecting ArXiv result)
        if message.strip().isdigit() and len(message.strip()) == 1:
            return "SELECT_ARXIV_RESULT"
        
        prompt = f"""
        Classify the intent of this message: '{message}'
        
        Choose from these categories:
        - ADD_PAPER (the user wants to add a new paper to their database)
        - ADD_NOTE (the user wants to add a research note)
        - SEARCH_PAPERS (the user wants to search for papers)
        - SEARCH_ARXIV (the user explicitly wants to search on ArXiv)
        - GET_PAPER (the user wants information about a specific paper)
        - GET_ALL_PAPERS (the user wants to see all papers in the database)
        - SUMMARIZE (the user wants a summary of a paper)
        - EXPLORE_TOPIC (the user wants to explore a research topic)
        - GENERAL_QUERY (the user is just chatting or asking a general question)
        
        Return only the category name.
        """
        
        response = letta_insights(prompt)
        return response.strip()
    
    def _extract_paper_details(self, message: str) -> Dict[str, Any]:
        """Extract paper details from a message."""
        prompt = f"""
        Extract the following information about a research paper from this message:
        Message: '{message}'
        
        Title: [The paper title]
        Authors: [The paper authors, separated by commas]
        URL: [A URL if provided, or "None"]
        Year: [Publication year if mentioned, or "Unknown"]
        Tags: [Keywords or topics, separated by commas]
        Abstract: [Paper abstract or summary if provided, or "None"]
        
        Format your response as JSON like this:
        {{
          "title": "the paper title",
          "authors": ["Author 1", "Author 2"],
          "url": "the url or None",
          "year": 2023,
          "tags": ["tag1", "tag2"],
          "abstract": "paper abstract or None"
        }}
        """
        
        response = letta_insights(prompt)
        try:
            paper_info = json.loads(response)
            
            # Clean up the data
            if paper_info.get("url") == "None":
                paper_info["url"] = ""
            
            if paper_info.get("abstract") == "None":
                paper_info["abstract"] = "No abstract provided."
            
            if paper_info.get("year") == "Unknown":
                # Default to current year if unknown
                paper_info["year"] = datetime.now().year
            
            # Convert year to int if it's a string
            if isinstance(paper_info.get("year"), str):
                try:
                    paper_info["year"] = int(paper_info["year"])
                except ValueError:
                    paper_info["year"] = datetime.now().year
            
            # Ensure title isn't None
            if paper_info.get("title") in [None, "None"]:
                if "machine learning" in message.lower():
                    paper_info["title"] = "Machine Learning Research"
                elif "neural" in message.lower():
                    paper_info["title"] = "Neural Networks Research"
                else:
                    paper_info["title"] = "Research Paper"
                    
            return paper_info
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error parsing paper details: {e}")
            # Fallback for parsing failure
            title = "Research Paper"
            # Try to extract a better title from the message
            if "on " in message and " in " in message:
                title_match = re.search(r"on\s+([^.]+?)\s+in", message)
                if title_match:
                    title = title_match.group(1)
            elif "about " in message:
                title_match = re.search(r"about\s+([^.]+)", message)
                if title_match:
                    title = title_match.group(1)
            
            return {
                "title": title,
                "authors": ["Unknown Author"],
                "url": "",
                "year": datetime.now().year,
                "tags": ["research"],
                "abstract": "No abstract provided."
            }
    
    def _extract_note_details(self, message: str) -> Dict[str, Any]:
        """Extract note details from a message."""
        prompt = f"""
        Extract the following information about a research note from this message:
        Message: '{message}'
        
        Paper ID: [The ID of the paper this note is for, or "None" if not specified]
        Content: [The main content of the note]
        Tags: [Keywords or topics for this note, separated by commas]
        
        Format your response as JSON like this:
        {{
          "paper_id": 1,
          "content": "the note content",
          "tags": ["tag1", "tag2"]
        }}
        """
        
        response = letta_insights(prompt)
        try:
            note_info = json.loads(response)
            if note_info.get("paper_id") == "None":
                note_info["paper_id"] = None
                
            return note_info
        except (json.JSONDecodeError, KeyError):
            # Fallback for parsing failure
            return {
                "paper_id": None,
                "content": message,
                "tags": []
            }
    
    def _extract_search_query(self, message: str) -> str:
        """Extract a search query from a message."""
        prompt = f"""
        Extract the main research topic or search query from this message:
        Message: '{message}'
        
        Respond with just the core search terms.
        """
        
        response = letta_insights(prompt)
        return response.strip()
    
    def _extract_paper_id(self, message: str) -> Optional[int]:
        """Extract a paper ID from a message."""
        # Look for patterns like "paper 3" or "#2"
        id_pattern = r'(?:paper|#)\s*(\d+)'
        match = re.search(id_pattern, message, re.IGNORECASE)
        
        if match:
            return int(match.group(1))
        
        # Use the model for more complex cases
        prompt = f"""
        Extract the paper ID number from this message: '{message}'
        If there's a paper number, respond with just that number.
        If there's no paper number, respond with 'None'.
        """
        
        response = letta_insights(prompt)
        try:
            result = response.strip()
            return int(result) if result != "None" else None
        except ValueError:
            return None
    
    def _extract_result_number(self, message: str) -> Optional[int]:
        """Extract an ArXiv result number from a message."""
        # For single digit responses
        if message.strip().isdigit():
            return int(message.strip())
            
        # Look for patterns like "result 3" or "#2"
        id_pattern = r'(?:result|paper|#)\s*(\d+)'
        match = re.search(id_pattern, message, re.IGNORECASE)
        
        if match:
            return int(match.group(1))
        
        # If no explicit number, see if they want to add the first result
        if any(term in message.lower() for term in ["first", "1st"]):
            return 1
        
        return None
    
    def search_arxiv(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search for papers on arXiv using the API."""
        try:
            # Format the query for URL
            encoded_query = urllib.parse.quote(query)
            url = f'http://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={max_results}'
            
            # Fetch data from arXiv
            with urllib.request.urlopen(url) as response:
                xml_data = response.read().decode('utf-8')
            
            # Parse XML
            namespace = {'atom': 'http://www.w3.org/2005/Atom'}
            root = ET.fromstring(xml_data)
            
            papers = []
            entries = root.findall('.//atom:entry', namespace)
            for entry in entries:
                try:
                    title_elem = entry.find('./atom:title', namespace)
                    title = title_elem.text.strip() if title_elem is not None else "Unknown Title"
                    
                    authors = []
                    author_elems = entry.findall('./atom:author/atom:name', namespace)
                    for author_elem in author_elems:
                        authors.append(author_elem.text.strip())
                    
                    # Get URL
                    url = ""
                    link_elems = entry.findall('./atom:link', namespace)
                    for link_elem in link_elems:
                        if link_elem.get('rel') == 'alternate' or link_elem.get('title') == 'pdf':
                            url = link_elem.get('href')
                            break
                    
                    # Get abstract
                    summary_elem = entry.find('./atom:summary', namespace)
                    abstract = summary_elem.text.strip() if summary_elem is not None else "No abstract available."
                    
                    # Get published date
                    published_elem = entry.find('./atom:published', namespace)
                    year = datetime.now().year
                    if published_elem is not None:
                        published_date = published_elem.text.strip()
                        # Extract year from the date (format: YYYY-MM-DDT...)
                        year = int(published_date[:4])
                    
                    # Get categories/tags
                    tags = []
                    category_elems = entry.findall('./atom:category', namespace)
                    for category_elem in category_elems:
                        term = category_elem.get('term')
                        if term:
                            tags.append(term)
                    
                    papers.append({
                        "title": title,
                        "authors": authors if authors else ["Unknown"],
                        "url": url,
                        "abstract": abstract,
                        "year": year,
                        "tags": tags if tags else ["research"]
                    })
                    
                except Exception as e:
                    print(f"Error parsing ArXiv entry: {e}")
                    continue
            
            # Store the ArXiv results in the global variable
            global ARXIV_RESULTS
            ARXIV_RESULTS = papers
            return papers
        
        except Exception as e:
            print(f"Error searching ArXiv: {e}")
            return []
    
    def _format_paper_list(self, papers: List[Dict[str, Any]]) -> str:
        """Format a list of papers for display."""
        if not papers:
            return "No papers found matching your criteria."
        
        formatted_papers = []
        for i, paper in enumerate(papers, 1):
            # For papers from the database, use their ID
            paper_id = paper.get("id", i)
            authors = ", ".join(paper["authors"][:3])  # Limit to first 3 authors
            if len(paper["authors"]) > 3:
                authors += ", et al."
                
            formatted_papers.append(f"{paper_id}. {paper['title']} ({paper['year']}) by {authors}")
        
        return "\n".join(formatted_papers)
    
    def _format_paper_details(self, paper: Dict[str, Any]) -> str:
        """Format paper details for display."""
        authors = ", ".join(paper["authors"])
        tags = ", ".join(paper["tags"])
        notes = []
        if "id" in paper:  # If it's from our database
            notes = self.research_db.get_paper_notes(paper["id"])
        
        details = [
            f"Title: {paper['title']}",
            f"Authors: {authors}",
            f"Year: {paper['year']}",
            f"Tags: {tags}",
            f"URL: {paper['url']}",
            f"Abstract: {paper['abstract']}"
        ]
        
        if "id" in paper:
            details.append(f"Notes: {len(notes)} note(s)")
        
        return "\n".join(details)
    
    def _summarize_paper(self, paper: Dict[str, Any]) -> str:
        """Summarize a paper using the Letta model."""
        abstract = paper["abstract"]
        prompt = f"""
        Summarize the following research paper abstract in 3-4 key points:
        
        Title: {paper['title']}
        Abstract: {abstract}
        
        Key findings:
        """
        
        response = letta_insights(prompt)
        return response.strip()
    
    def _add_arxiv_paper(self, index: int) -> str:
        """Add a paper from the ArXiv results."""
        global ARXIV_RESULTS
        
        # Check if the index is valid
        if not ARXIV_RESULTS or index <= 0 or index > len(ARXIV_RESULTS):
            return "I don't have that ArXiv result available. Please search for papers first or provide a valid result number."
        
        # Get the paper data
        paper_data = ARXIV_RESULTS[index - 1]
        
        # Add the paper to the database
        paper = self.research_db.add_paper(
            title=paper_data["title"],
            authors=paper_data["authors"],
            url=paper_data["url"],
            abstract=paper_data["abstract"],
            year=paper_data["year"],
            tags=paper_data["tags"]
        )
        
        return f"I've added '{paper_data['title']}' to your research database as paper #{paper['id']}. Would you like to add notes to this paper?"
    
    def process_message(self, message: str) -> str:
        """Process a user message and return a response."""
        intent = self._detect_intent(message)
        
        if intent == "SELECT_ARXIV_RESULT":
            try:
                result_num = int(message.strip())
                return self._add_arxiv_paper(result_num)
            except ValueError:
                return "Please provide a valid result number."
        
        elif intent == "ADD_PAPER":
            # Check if the user wants to add a paper from ArXiv results
            result_num = self._extract_result_number(message)
            if result_num is not None:
                return self._add_arxiv_paper(result_num)
            
            # Otherwise extract details and add a new paper
            paper_details = self._extract_paper_details(message)
            paper = self.research_db.add_paper(
                title=paper_details["title"],
                authors=paper_details["authors"],
                url=paper_details["url"],
                abstract=paper_details["abstract"],
                year=paper_details["year"],
                tags=paper_details["tags"]
            )
            
            return f"I've added '{paper_details['title']}' to your research database as paper #{paper['id']}. Would you like to add notes to this paper?"
        
        elif intent == "ADD_NOTE":
            note_details = self._extract_note_details(message)
            
            if note_details["paper_id"] is None:
                return "To which paper would you like to add this note? Please specify a paper ID."
            
            paper = self.research_db.get_paper(note_details["paper_id"])
            if not paper:
                return f"I couldn't find paper #{note_details['paper_id']}. Please check the ID and try again."
            
            note = self.research_db.add_note(
                paper_id=note_details["paper_id"],
                content=note_details["content"],
                tags=note_details["tags"]
            )
            
            return f"I've added your note to paper #{note_details['paper_id']} ('{paper['title']}'). Is there anything else you'd like to do?"
        
        elif intent in ["SEARCH_PAPERS", "SEARCH_ARXIV"]:
            query = self._extract_search_query(message)
            
            # First check our database
            local_papers = self.research_db.search_papers(query)
            
            # Extract number of results if mentioned
            max_results = 5  # Default
            num_match = re.search(r'(\d+)\s+(?:papers|results)', message)
            if num_match:
                max_results = int(num_match.group(1))
            
            # Then check ArXiv if explicitly requested or no local results
            arxiv_papers = []
            if intent == "SEARCH_ARXIV" or not local_papers:
                arxiv_papers = self.search_arxiv(query, max_results)
            
            response = ""
            if local_papers:
                response += f"Here are the papers in your database related to '{query}':\n{self._format_paper_list(local_papers)}\n\n"
            
            if arxiv_papers:
                response += f"Here are the latest papers from ArXiv about '{query}':\n{self._format_paper_list(arxiv_papers)}\n\n"
                response += "Would you like me to add any of these ArXiv papers to your database? Just let me know the number."
            elif not local_papers:
                # Fall back to ArXiv search if nothing was found
                arxiv_papers = self.search_arxiv(query, max_results)
                if arxiv_papers:
                    response = f"I didn't find any papers in your database, but here are some papers from ArXiv about '{query}':\n{self._format_paper_list(arxiv_papers)}\n\nWould you like me to add any of these to your database? Just let me know the number."
                else:
                    response = f"I couldn't find any papers related to '{query}' in your database or on ArXiv. Would you like to try a different search term?"
            
            return response.strip()
        
        elif intent == "GET_PAPER":
            paper_id = self._extract_paper_id(message)
            
            if paper_id is None:
                return "Which paper would you like information about? Please specify a paper ID."
            
            paper = self.research_db.get_paper(paper_id)
            if not paper:
                return f"I couldn't find paper #{paper_id}. Please check the ID and try again."
            
            return self._format_paper_details(paper)
        
        elif intent == "GET_ALL_PAPERS":
            papers = self.research_db.get_all_papers()
            if not papers:
                return "Your research database is currently empty. Would you like me to help you find some papers to add?"
            
            return f"Here are all papers in your database:\n{self._format_paper_list(papers)}"
        
        elif intent == "SUMMARIZE":
            paper_id = self._extract_paper_id(message)
            
            if paper_id is None:
                return "Which paper would you like me to summarize? Please specify a paper ID."
            
            paper = self.research_db.get_paper(paper_id)
            if not paper:
                return f"I couldn't find paper #{paper_id}. Please check the ID and try again."
            
            summary = self._summarize_paper(paper)
            return f"Summary of '{paper['title']}':\n\n{summary}"
        
        elif intent == "EXPLORE_TOPIC":
            query = self._extract_search_query(message)
            
            # First check local database
            papers = self.research_db.search_papers(query)
            
            # Then check arXiv (limit to 3 for relevance)
            arxiv_papers = self.search_arxiv(query, 3)
            
            # Generate insights
            prompt = f"""
            Generate insights about research on '{query}' based on these papers:
            
            Local database papers:
            {self._format_paper_list(papers)}
            
            ArXiv papers:
            {self._format_paper_list(arxiv_papers)}
            
            Key research directions and trends in {query}:
            """
            
            insights = letta_insights(prompt)
            
            response = f"# Research on '{query}'\n\n"
            
            if papers:
                response += f"## Papers in your database:\n{self._format_paper_list(papers)}\n\n"
            
            if arxiv_papers:
                response += f"## Recent papers on arXiv:\n{self._format_paper_list(arxiv_papers)}\n\n"
            
            response += f"## Research Insights:\n{insights.strip()}\n\n"
            response += "Would you like to explore any of these papers in more detail?"
            
            return response
        
        else:  # GENERAL_QUERY
            # Use the model to generate a response
            context = {
                "paper_count": len(self.research_db.data["papers"]),
                "topics": ", ".join(self.research_db.get_topics()[:5]) if self.research_db.get_topics() else "none"
            }
            
            prompt = f"""
            You are a helpful and knowledgeable research assistant named ResearchPal.
            Your job is to help researchers manage their papers, take notes, and explore research topics.
            Respond in a conversational but academic tone.
            
            Context: 
            The user has {context['paper_count']} papers in their database.
            Some topics in their research include: {context['topics']}
            
            User: {message}
            
            ResearchPal:
            """
            
            response = letta_insights(prompt)
            return response.strip()


def main():
    # Initialize the research database and assistant
    research_db = ResearchDatabase()
    assistant = ResearchAssistant(research_db)
    
    print("ResearchPal: Hello! I'm your research assistant. How can I help with your academic work today?")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("ResearchPal: Goodbye! Good luck with your research!")
            break
        
        response = assistant.process_message(user_input)
        # Store conversation in memory
        CONVERSATION_MEMORY.append((user_input, response))
        print(f"ResearchPal: {response}")

if __name__ == "__main__":
    main()