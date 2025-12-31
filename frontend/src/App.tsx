import { useState } from 'react'
import { Container, Typography, Box, CssBaseline, ThemeProvider, createTheme } from '@mui/material'
import SearchBar from './components/SearchBar'
import MusicDisplay from './components/MusicDisplay'
import Metronome from './components/Metronome'
import { SearchResponse } from './types'

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
})

function App() {
  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null)
  const [loading, setLoading] = useState<boolean>(false)

  const handleSearch = async (query: string): Promise<void> => {
    setLoading(true)
    try {
      const response = await fetch('/api/search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query }),
      })
      const data: SearchResponse = await response.json()
      setSearchResults(data)
    } catch (error) {
      console.error('Search error:', error)
      setSearchResults({ 
        title: '',
        description: '',
        tablature: '',
        musicSheet: '',
        error: 'Failed to fetch results' 
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Box sx={{ mb: 4, textAlign: 'center' }}>
          <Typography variant="h3" component="h1" gutterBottom>
            🎵 Music AI Search
          </Typography>
          <Typography variant="subtitle1" color="text.secondary">
            Search for songs, chord progressions, and musical patterns
          </Typography>
        </Box>

        <SearchBar onSearch={handleSearch} loading={loading} />

        {searchResults && (
          <Box sx={{ mt: 4 }}>
            <MusicDisplay results={searchResults} />
            <Metronome />
          </Box>
        )}
      </Container>
    </ThemeProvider>
  )
}

export default App

