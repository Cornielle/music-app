import json
from pathlib import Path
from typing import List, Dict, Any
from app.models.schemas import MusicDocument
from app.config import settings
from app.services.knowledge_config import (
    KnowledgeCategory,
    find_knowledge_files,
    KNOWLEDGE_CONFIGS
)


class MusicKnowledgeLoader:
    def __init__(self, knowledge_path: str = None):
        self.knowledge_path = Path(knowledge_path or settings.MUSIC_KNOWLEDGE_PATH)
    
    def _load_json_file(self, file_path: Path, config) -> List[Dict[str, Any]]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            items = data.get(config.key_in_json, [])
            if not isinstance(items, list):
                print(f"⚠️  {file_path}: '{config.key_in_json}' no es una lista")
                return []
            return items
        except json.JSONDecodeError as e:
            print(f"❌ Error parseando JSON {file_path}: {e}")
            return []
        except Exception as e:
            print(f"❌ Error leyendo {file_path}: {e}")
            return []
    
    def _create_document_from_item(
        self,
        item: Dict[str, Any],
        category: KnowledgeCategory,
        document_type: str,
        source_file: str
    ) -> MusicDocument:
        title = item.get('name', item.get('title', 'unknown'))
        safe_title = title.replace(' ', '_').replace('/', '_').lower()
        file_id = Path(source_file).stem
        doc_id = f"{document_type}_{file_id}_{safe_title}"
        text_parts = self._build_searchable_text(item, category, document_type)
        text = ". ".join(text_parts)
        metadata = self._extract_metadata(item, category)
        return MusicDocument(
            id=doc_id,
            text=text,
            title=title,
            category=category.value,
            metadata=metadata,
            tablature=item.get('tablature'),
            abc_notation=item.get('abc_notation', item.get('abcNotation'))
        )
    
    def _build_searchable_text(
        self,
        item: Dict[str, Any],
        category: KnowledgeCategory,
        document_type: str
    ) -> List[str]:
        text_parts = []
        title = item.get('name', item.get('title', ''))
        if title:
            text_parts.append(f"{document_type.capitalize()}: {title}")
        description = item.get('description', '')
        if description:
            text_parts.append(description)
        if category == KnowledgeCategory.CHORD_PROGRESSIONS:
            chords = item.get('chords', [])
            if chords:
                text_parts.append(f"Acordes: {', '.join(chords)}")
            key = item.get('key', '')
            if key:
                text_parts.append(f"En la tonalidad de {key}")
            examples = item.get('examples', [])
            if examples:
                text_parts.append(f"Ejemplos: {', '.join(examples)}")
        elif category == KnowledgeCategory.SCALES:
            notes = item.get('notes', [])
            if notes:
                text_parts.append(f"Notas: {', '.join(notes)}")
            intervals = item.get('intervals', [])
            if intervals:
                text_parts.append(f"Intervalos: {', '.join(intervals)}")
        elif category == KnowledgeCategory.SONGS:
            artist = item.get('artist', '')
            if artist:
                text_parts.append(f"Artista: {artist}")
            genre = item.get('genre', [])
            if genre:
                if isinstance(genre, list):
                    text_parts.append(f"Género: {', '.join(genre)}")
                else:
                    text_parts.append(f"Género: {genre}")
        return text_parts
    
    def _extract_metadata(
        self,
        item: Dict[str, Any],
        category: KnowledgeCategory
    ) -> Dict[str, Any]:
        metadata = {}
        if 'key' in item:
            metadata['key'] = item['key']
        if 'tempo' in item or 'bpm' in item:
            metadata['tempo'] = item.get('tempo', item.get('bpm'))
        if 'genre' in item:
            metadata['genre'] = item['genre']
        if category == KnowledgeCategory.CHORD_PROGRESSIONS:
            if 'chords' in item:
                metadata['chords'] = item['chords']
            if 'roman_numerals' in item:
                metadata['roman_numerals'] = item['roman_numerals']
            if 'examples' in item:
                metadata['examples'] = item['examples']
        elif category == KnowledgeCategory.SCALES:
            if 'notes' in item:
                metadata['notes'] = item['notes']
            if 'intervals' in item:
                metadata['intervals'] = item['intervals']
        elif category == KnowledgeCategory.SONGS:
            if 'artist' in item:
                metadata['artist'] = item['artist']
            if 'album' in item:
                metadata['album'] = item['album']
            if 'year' in item:
                metadata['year'] = item['year']
            if 'difficulty' in item:
                metadata['difficulty'] = item['difficulty']
        return metadata
    
    def load_all(self) -> List[MusicDocument]:
        all_documents = []
        
        if not self.knowledge_path.exists():
            print(f"⚠️  Ruta de conocimiento no existe: {self.knowledge_path}")
            return all_documents
        
        found_files = find_knowledge_files(self.knowledge_path)
        
        print(f"📚 Buscando conocimiento en: {self.knowledge_path}")
        
        for category, file_paths in found_files.items():
            
            if not file_paths:
                continue
            config = next(
                (c for c in KNOWLEDGE_CONFIGS if c.category == category),
                None
            )
            
            if not config:
                print(f"⚠️  No hay configuración para categoría: {category.value}")
                continue
            print(f"  📁 {category.value}: {len(file_paths)} archivo(s)")
            
            for file_path in file_paths:
                items = self._load_json_file(file_path, config)
                if not items:
                    continue
                for item in items:
                    try:
                        doc = self._create_document_from_item(
                            item=item,
                            category=category,
                            document_type=config.document_type,
                            source_file=str(file_path.relative_to(self.knowledge_path))
                        )
                        all_documents.append(doc)
                    except Exception as e:
                        print(f"  ⚠️  Error creando documento desde {file_path}: {e}")
                        continue
                    
        print(f"✅ Cargados {len(all_documents)} documentos en total")
        return all_documents
    
    def load_by_category(self, category: KnowledgeCategory) -> List[MusicDocument]:
        all_docs = self.load_all()
        return [doc for doc in all_docs if doc.category == category.value]
    
    def get_loaded_files_info(self) -> Dict[str, Any]:
        found_files = find_knowledge_files(self.knowledge_path)
        info = {
            "base_path": str(self.knowledge_path),
            "categories": {}
        }
        for category, file_paths in found_files.items():
            if file_paths:
                info["categories"][category.value] = {
                    "file_count": len(file_paths),
                    "files": [str(f.name) for f in file_paths]
                }
        return info
