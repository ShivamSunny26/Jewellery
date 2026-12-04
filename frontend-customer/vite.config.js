import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': 'http://localhost:8000',
      '/graphql': 'http://localhost:8000',
      '/media': 'http://localhost:8000',
      '/robots.txt': 'http://localhost:8000',
      '/sitemap.xml': 'http://localhost:8000'
    }
  }
})
