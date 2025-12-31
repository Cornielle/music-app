export interface SearchRequest {
  query: string
}

export interface SearchResponse {
  title: string
  description: string
  tablature: string
  musicSheet: string
  error?: string
}

export interface MusicDisplayProps {
  results: SearchResponse
}

export interface SearchBarProps {
  onSearch: (query: string) => void
  loading: boolean
}

export interface TablatureDisplayProps {
  data?: string | string[] | null
}

export interface MusicSheetDisplayProps {
  data?: string | string[] | null
}

