import { useEffect, useRef } from 'react'
import { Box, Typography } from '@mui/material'
import { TablatureDisplayProps } from '../types'

const TablatureDisplay: React.FC<TablatureDisplayProps> = ({ data }) => {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (data && containerRef.current) {
      // Render tablature - for now, display as formatted text
      // In a full implementation, you'd use a library like VexTab or similar
      containerRef.current.innerHTML = formatTablature(data)
    }
  }, [data])

  const formatTablature = (tabData: string | string[]): string => {
    if (typeof tabData === 'string') {
      // If it's already formatted as text, preserve line breaks
      return tabData.split('\n').map(line => `<div style="font-family: monospace; font-size: 14px; line-height: 1.6;">${line}</div>`).join('')
    }
    
    // If it's structured data, format it
    if (Array.isArray(tabData)) {
      return tabData.map(line => `<div style="font-family: monospace; font-size: 14px; line-height: 1.6;">${line}</div>`).join('')
    }
    
    return '<div>No tablature data available</div>'
  }

  if (!data) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography color="text.secondary">No tablature available</Typography>
      </Box>
    )
  }

  return (
    <Box
      ref={containerRef}
      sx={{
        p: 2,
        bgcolor: 'grey.50',
        borderRadius: 1,
        border: '1px solid',
        borderColor: 'divider',
        minHeight: '200px',
        overflow: 'auto',
      }}
    />
  )
}

export default TablatureDisplay

