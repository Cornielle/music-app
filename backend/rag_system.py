import json
import os
from pathlib import Path
from typing import List, Dict, Any
import re

class MusicRAG:
    def __init__(self, knowledge_base_path: str = "music_knowledge"):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.knowledge_cache: Dict[str, List[Dict[str, Any]]] = {}
        self._load_knowledge_base()
    
    def _load_knowledge_base(self):
        if not self.knowledge_base_path.exists():
            print(f"Warning: Knowledge base path {self.knowledge_base_path} does not exist")
            return
        progressions_file = self.knowledge_base_path / "chord_progressions" / "common_progressions.json"
        if progressions_file.exists():
            with open(progressions_file, 'r') as f:
                data = json.load(f)
                self.knowledge_cache['progressions'] = data.get('progressions', [])
        scales_file = self.knowledge_base_path / "scales" / "major_scales.json"
        if scales_file.exists():
            with open(scales_file, 'r') as f:
                data = json.load(f)
                self.knowledge_cache['scales'] = data.get('scales', [])
    
    def _calculate_relevance(self, query: str, item: Dict[str, Any]) -> float:
        query_lower = query.lower()
        score = 0.0
        if 'name' in item:
            if query_lower in item['name'].lower():
                score += 3.0
            for word in query_lower.split():
                if word in item['name'].lower():
                    score += 1.0
        if 'description' in item:
            for word in query_lower.split():
                if word in item['description'].lower():
                    score += 0.5
        if 'examples' in item:
            for example in item['examples']:
                if query_lower in example.lower():
                    score += 2.0
        if 'chords' in item:
            for chord in item['chords']:
                if chord.lower() in query_lower:
                    score += 1.5
        if 'notes' in item:
            for note in item['notes']:
                if note.lower() in query_lower:
                    score += 1.0
        return score
    
    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        results = []
        for category, items in self.knowledge_cache.items():
            for item in items:
                relevance = self._calculate_relevance(query, item)
                if relevance > 0:
                    results.append({
                        'item': item,
                        'category': category,
                        'relevance': relevance
                    })
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results[:top_k]
    
    def build_context_prompt(self, query: str) -> str:
        relevant_items = self.search(query, top_k=3)
        if not relevant_items:
            return ""
        context_parts = ["Here is some relevant music knowledge to help you answer:\n\n"]
        for result in relevant_items:
            item = result['item']
            category = result['category']
            context_parts.append(f"--- {category.upper()} ---\n")
            if 'name' in item:
                context_parts.append(f"Name: {item['name']}\n")
            if 'description' in item:
                context_parts.append(f"Description: {item['description']}\n")
            if 'chords' in item:
                context_parts.append(f"Chords: {', '.join(item['chords'])}\n")
            if 'notes' in item:
                context_parts.append(f"Notes: {', '.join(item['notes'])}\n")
            if 'tablature' in item:
                context_parts.append(f"Tablature:\n{item['tablature']}\n")
            if 'abc_notation' in item:
                context_parts.append(f"ABC Notation:\n{item['abc_notation']}\n")
            if 'examples' in item:
                context_parts.append(f"Examples: {', '.join(item['examples'])}\n")
            context_parts.append("\n")
        return "\n".join(context_parts)
