import { useState, useRef, useEffect } from 'react'
import {
  Box,
  Paper,
  Typography,
  Slider,
  IconButton,
  Button,
  Grid,
} from '@mui/material'
import type { SliderProps } from '@mui/material'
import { PlayArrow, Pause, Stop } from '@mui/icons-material'

const Metronome: React.FC = () => {
  const [isPlaying, setIsPlaying] = useState<boolean>(false)
  const [bpm, setBpm] = useState<number>(120)
  const [beat, setBeat] = useState<number>(0)
  const intervalRef = useRef<NodeJS.Timeout | null>(null)
  const audioContextRef = useRef<AudioContext | null>(null)

  useEffect(() => {
    // Create audio context for metronome click sound
    audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)()
    
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
      }
      if (audioContextRef.current) {
        audioContextRef.current.close()
      }
    }
  }, [])

  const playClick = (isAccent: boolean = false): void => {
    if (!audioContextRef.current) return
    
    const oscillator = audioContextRef.current.createOscillator()
    const gainNode = audioContextRef.current.createGain()
    
    oscillator.connect(gainNode)
    gainNode.connect(audioContextRef.current.destination)
    
    oscillator.frequency.value = isAccent ? 800 : 600
    oscillator.type = 'sine'
    
    gainNode.gain.setValueAtTime(0.3, audioContextRef.current.currentTime)
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContextRef.current.currentTime + 0.1)
    
    oscillator.start(audioContextRef.current.currentTime)
    oscillator.stop(audioContextRef.current.currentTime + 0.1)
  }

  const startMetronome = (): void => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
    }
    
    setIsPlaying(true)
    const interval = 60000 / bpm // Convert BPM to milliseconds
    
    intervalRef.current = setInterval(() => {
      setBeat((prevBeat) => {
        const newBeat = (prevBeat + 1) % 4
        playClick(newBeat === 0) // Accent on first beat
        return newBeat
      })
    }, interval)
  }

  const stopMetronome = (): void => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
    setIsPlaying(false)
    setBeat(0)
  }

  const handleBpmChange: SliderProps['onChange'] = (_event, newValue) => {
    const bpmValue = Array.isArray(newValue) ? newValue[0] : newValue
    setBpm(bpmValue)
    if (isPlaying) {
      stopMetronome()
      startMetronome()
    }
  }

  return (
    <Paper elevation={3} sx={{ p: 3, mt: 3 }}>
      <Typography variant="h6" gutterBottom>
        Metronome
      </Typography>
      
      <Grid container spacing={3} alignItems="center">
        <Grid item xs={12} md={6}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <IconButton
              color="primary"
              onClick={isPlaying ? stopMetronome : startMetronome}
              size="large"
            >
              {isPlaying ? <Pause /> : <PlayArrow />}
            </IconButton>
            
            <Button
              variant="outlined"
              startIcon={<Stop />}
              onClick={stopMetronome}
              disabled={!isPlaying}
            >
              Stop
            </Button>
            
            <Box sx={{ flexGrow: 1, ml: 2 }}>
              <Typography gutterBottom>
                BPM: {bpm}
              </Typography>
              <Slider
                value={bpm}
                onChange={handleBpmChange}
                min={40}
                max={200}
                step={1}
                disabled={isPlaying}
              />
            </Box>
          </Box>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Box sx={{ display: 'flex', justifyContent: 'center', gap: 1 }}>
            {[0, 1, 2, 3].map((index) => (
              <Box
                key={index}
                sx={{
                  width: 40,
                  height: 40,
                  borderRadius: '50%',
                  bgcolor: beat === index ? 'primary.main' : 'grey.300',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: beat === index ? 'white' : 'text.secondary',
                  fontWeight: 'bold',
                  transition: 'all 0.2s',
                }}
              >
                {index + 1}
              </Box>
            ))}
          </Box>
        </Grid>
      </Grid>
    </Paper>
  )
}

export default Metronome

