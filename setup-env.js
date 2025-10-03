// Quick setup script for environment variables
const fs = require('fs');

const envContent = `# Supabase Configuration
VITE_SUPABASE_URL=https://fnhdseldroycgytaehnw.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuaGRzZWxkcm95Y2d5dGFlbmh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk1MTI4NTAsImV4cCI6MjA3NTA4ODg1MH0.tUyRABxLz1wK4PiyX5wKJLgsYcH0Mf3eJxu1Ri-P7aM

# API Configuration
VITE_API_BASE_URL=/api

# Socket Configuration (update with your Netlify domain after deployment)
VITE_SOCKET_URL=wss://your-domain.netlify.app

# Netlify Functions Environment Variables
SUPABASE_URL=https://fnhdseldroycgytaehnw.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuaGRzZWxkcm95Y2d5dGFlbmh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk1MTI4NTAsImV4cCI6MjA3NTA4ODg1MH0.tUyRABxLz1wK4PiyX5wKJLgsYcH0Mf3eJxu1Ri-P7aM`;

try {
  fs.writeFileSync('.env', envContent);
  console.log('✅ .env file created successfully!');
  console.log('📝 Your Supabase credentials have been configured.');
  console.log('🚀 You can now run: npm run dev');
} catch (error) {
  console.error('❌ Error creating .env file:', error.message);
  console.log('📝 Please create .env file manually with the following content:');
  console.log(envContent);
}
