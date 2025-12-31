import { useEffect, useRef } from 'react'
import { Box, Typography } from '@mui/material'
import abcjs from 'abcjs'
import 'abcjs/abcjs-audio.css'
import { MusicSheetDisplayProps } from '../types'

const MusicSheetDisplay: React.FC<MusicSheetDisplayProps> = ({ data }) => {
  const sheetRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (data && sheetRef.current) {
      // Clear previous content
      sheetRef.current.innerHTML = ''
      
      // Format ABC notation if it's a string
      const abcNotation = typeof data === 'string' 
        ? data 
        : formatToABC(data)
      
      if (abcNotation) {
        try {
          abcjs.renderAbc(sheetRef.current, abcNotation, {
            responsive: 'resize',
            staffwidth: 700,
            scale: 1.0,
            paddingleft: 10,
            paddingright: 10,
            paddingtop: 20,
            paddingbottom: 20,
          })
        } catch (error) {
          console.error('Error rendering ABC notation:', error)
          if (sheetRef.current) {
            sheetRef.current.innerHTML = '<p>Error rendering music notation</p>'
          }
        }
      }
    }
  }, [data])

  const formatToABC = (musicData: string | string[]): string | null => {
    // If it's already in ABC format, return it
    if (typeof musicData === 'string' && musicData.includes('X:')) {
      return musicData
    }
    
    // Otherwise, try to create a basic ABC notation
    // This is a simplified converter - in production, you'd want a more robust solution
    if (Array.isArray(musicData)) {
      let abc = 'X:1\nM:4/4\nL:1/4\nK:C\n'
      musicData.forEach(note => {
        abc += note + ' '
      })
      return abc
    }
    
    return null
  }

  if (!data) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography color="text.secondary">No music sheet available</Typography>
      </Box>
    )
  }

  return (
    <Box
      sx={{
        p: 2,
        bgcolor: 'white',
        borderRadius: 1,
        border: '1px solid',
        borderColor: 'divider',
        minHeight: '300px',
        overflow: 'auto',
      }}
    >
      <div ref={sheetRef} />
    </Box>
  )
}

export default MusicSheetDisplay

