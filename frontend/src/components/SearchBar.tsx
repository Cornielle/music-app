import { useState, FormEvent, ChangeEvent } from 'react'
import {
  Box,
  TextField,
  Button,
  Paper,
  InputAdornment,
  CircularProgress,
} from '@mui/material'
import { Search as SearchIcon, MusicNote as MusicNoteIcon } from '@mui/icons-material'
import { SearchBarProps } from '../types'

const SearchBar: React.FC<SearchBarProps> = ({ onSearch, loading }) => {
  const [query, setQuery] = useState<string>('')

  const handleSubmit = (e: FormEvent<HTMLFormElement>): void => {
    e.preventDefault()
    if (query.trim()) {
      onSearch(query.trim())
    }
  }

  const handleChange = (e: ChangeEvent<HTMLInputElement>): void => {
    setQuery(e.target.value)
  }

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box component="form" onSubmit={handleSubmit}>
        <TextField
          fullWidth
          label="Search for songs, chord progressions, or musical patterns"
          value={query}
          onChange={handleChange}
          placeholder="e.g., 'C major scale', 'Stairway to Heaven tab', 'ii-V-I progression'"
          disabled={loading}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <MusicNoteIcon color="action" />
              </InputAdornment>
            ),
            endAdornment: loading && (
              <InputAdornment position="end">
                <CircularProgress size={20} />
              </InputAdornment>
            ),
          }}
          sx={{ mb: 2 }}
        />
        <Button
          type="submit"
          variant="contained"
          fullWidth
          size="large"
          disabled={loading || !query.trim()}
          startIcon={<SearchIcon />}
        >
          {loading ? 'Searching...' : 'Search'}
        </Button>
      </Box>
    </Paper>
  )
}

export default SearchBar

