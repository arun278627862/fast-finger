# 🚀 Quick Start Guide

Your Supabase project is ready! Here's how to get your Fast Finger Response game running:

## Step 1: Set Up Database

1. **Go to your Supabase Dashboard**: https://supabase.com/dashboard/project/fnhdseldroycgytaehnw
2. **Navigate to SQL Editor**
3. **Copy and paste the entire contents of `supabase-schema.sql`**
4. **Click "Run" to execute the schema**

This will create all the necessary tables and set up the database.

## Step 2: Set Up Environment Variables

Run this command to create your `.env` file:

```bash
node setup-env.js
```

Or manually create a `.env` file with:

```env
# Supabase Configuration
VITE_SUPABASE_URL=https://fnhdseldroycgytaehnw.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuaGRzZWxkcm95Y2d5dGFlbmh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk1MTI4NTAsImV4cCI6MjA3NTA4ODg1MH0.tUyRABxLz1wK4PiyX5wKJLgsYcH0Mf3eJxu1Ri-P7aM

# API Configuration
VITE_API_BASE_URL=/api

# Socket Configuration (update with your Netlify domain after deployment)
VITE_SOCKET_URL=wss://your-domain.netlify.app

# Netlify Functions Environment Variables
SUPABASE_URL=https://fnhdseldroycgytaehnw.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuaGRzZWxkcm95Y2d5dGFlbmh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk1MTI4NTAsImV4cCI6MjA3NTA4ODg1MH0.tUyRABxLz1wK4PiyX5wKJLgsYcH0Mf3eJxu1Ri-P7aM
```

## Step 3: Install Dependencies

```bash
npm install
```

## Step 4: Test Locally

```bash
npm run dev
```

Visit `http://localhost:8888` to test your application!

## Step 5: Deploy to Netlify

1. **Push to GitHub** (if not already done)
2. **Go to Netlify.com** and create a new site
3. **Connect your GitHub repository**
4. **Set build settings**:
   - Build command: `npm run build`
   - Publish directory: `dist`
5. **Add environment variables** in Netlify dashboard:
   - `VITE_SUPABASE_URL` = `https://fnhdseldroycgytaehnw.supabase.co`
   - `VITE_SUPABASE_ANON_KEY` = `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuaGRzZWxkcm95Y2d5dGFlbmh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk1MTI4NTAsImV4cCI6MjA3NTA4ODg1MH0.tUyRABxLz1wK4PiyX5wKJLgsYcH0Mf3eJxu1Ri-P7aM`
   - `SUPABASE_URL` = `https://fnhdseldroycgytaehnw.supabase.co`
   - `SUPABASE_ANON_KEY` = `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuaGRzZWxkcm95Y2d5dGFlbmh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk1MTI4NTAsImV4cCI6MjA3NTA4ODg1MH0.tUyRABxLz1wK4PiyX5wKJLgsYcH0Mf3eJxu1Ri-P7aM`
6. **Deploy!**

## Step 6: Enable Real-time in Supabase

1. **Go to your Supabase Dashboard**
2. **Navigate to Database > Replication**
3. **Enable real-time for these tables**:
   - `teams`
   - `game_sessions`
   - `game_logs`
   - `team_rankings`
   - `team_scores`
   - `winners_announcements`

## Step 7: Update Socket URL

After deployment, update your Netlify environment variables:
- `VITE_SOCKET_URL` = `wss://your-site-name.netlify.app`

## 🎮 Testing Your Game

1. **Admin Panel** (`/`): Manage teams and control the game
2. **Display Screen** (`/display.html`): Shows game results
3. **Buzz-in Page** (`/buzz.html`): Teams can buzz in

## 🔧 Troubleshooting

- **Database issues**: Check that the schema was applied correctly
- **Real-time not working**: Ensure real-time is enabled for all tables
- **Build errors**: Check that all dependencies are installed
- **CORS issues**: Verify your domain is added to Supabase allowed origins

## 📞 Need Help?

Check the full `DEPLOYMENT.md` guide for detailed instructions and troubleshooting tips!
