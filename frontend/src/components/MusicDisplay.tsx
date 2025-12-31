import { useState, SyntheticEvent } from 'react'
import { Box, Paper, Typography, Tabs, Tab } from '@mui/material'
import { MusicNote, Tab as TabIcon } from '@mui/icons-material'
import TablatureDisplay from './TablatureDisplay'
import MusicSheetDisplay from './MusicSheetDisplay'
import { MusicDisplayProps } from '../types'

const MusicDisplay: React.FC<MusicDisplayProps> = ({ results }) => {
  const [tabValue, setTabValue] = useState<number>(0)

  const handleTabChange = (_event: SyntheticEvent, newValue: number): void => {
    setTabValue(newValue)
  }

  if (results.error) {
    return (
      <Paper elevation={3} sx={{ p: 3, mt: 2 }}>
        <Typography color="error">{results.error}</Typography>
      </Paper>
    )
  }

  return (
    <Paper elevation={3} sx={{ p: 3, mt: 2 }}>
      <Typography variant="h5" gutterBottom>
        {results.title || 'Music Results'}
      </Typography>

      <Tabs value={tabValue} onChange={handleTabChange} sx={{ mb: 3 }}>
        <Tab icon={<TabIcon />} label="Tablature" />
        <Tab icon={<MusicNote />} label="Music Sheet" />
      </Tabs>

      <Box sx={{ mt: 2 }}>
        {tabValue === 0 && <TablatureDisplay data={results.tablature} />}
        {tabValue === 1 && <MusicSheetDisplay data={results.musicSheet} />}
      </Box>

      {results.description && (
        <Box sx={{ mt: 3 }}>
          <Typography variant="body2" color="text.secondary">
            {results.description}
          </Typography>
        </Box>
      )}
    </Paper>
  )
}

export default MusicDisplay

