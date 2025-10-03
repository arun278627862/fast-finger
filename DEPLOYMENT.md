# Fast Finger Response - Deployment Guide

This guide will help you deploy the Fast Finger Response game to Netlify with Supabase as the backend.

## Prerequisites

- GitHub account
- Netlify account
- Supabase account
- Node.js 18+ installed locally

## Step 1: Supabase Setup

### 1.1 Create Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign up/login
2. Click "New Project"
3. Choose your organization
4. Enter project details:
   - Name: `fast-finger-response`
   - Database Password: (generate a strong password)
   - Region: Choose closest to your users
5. Click "Create new project"
6. Wait for the project to be ready (2-3 minutes)

### 1.2 Set Up Database Schema

1. Go to the SQL Editor in your Supabase dashboard
2. Copy the contents of `supabase-schema.sql`
3. Paste it into the SQL Editor
4. Click "Run" to execute the schema
5. Verify the tables were created in the Table Editor

### 1.3 Get API Keys

1. Go to Settings > API in your Supabase dashboard
2. Copy the following values:
   - Project URL (e.g., `https://your-project.supabase.co`)
   - Anon public key (starts with `eyJ...`)

## Step 2: Local Development Setup

### 2.1 Clone and Install

```bash
# Clone the repository
git clone <your-repo-url>
cd fast-finger-response

# Install dependencies
npm install
```

### 2.2 Environment Variables

Create a `.env` file in the root directory:

```env
# Supabase Configuration
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key

# API Configuration
VITE_API_BASE_URL=/api

# Socket Configuration (for local development)
VITE_SOCKET_URL=http://localhost:8888
```

### 2.3 Test Locally

```bash
# Start development server
npm run dev

# Or use Netlify CLI
npm run netlify:dev
```

Visit `http://localhost:8888` to test the application.

## Step 3: Netlify Deployment

### 3.1 Connect Repository

1. Go to [netlify.com](https://netlify.com) and sign up/login
2. Click "New site from Git"
3. Choose your Git provider (GitHub, GitLab, or Bitbucket)
4. Select your repository
5. Configure build settings:
   - Build command: `npm run build`
   - Publish directory: `dist`
   - Node version: `18`

### 3.2 Environment Variables

In your Netlify site dashboard:

1. Go to Site settings > Environment variables
2. Add the following variables:

```
VITE_SUPABASE_URL = https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY = your-anon-key
SUPABASE_URL = https://your-project.supabase.co
SUPABASE_ANON_KEY = your-anon-key
```

### 3.3 Deploy

1. Click "Deploy site"
2. Wait for the build to complete
3. Your site will be available at `https://your-site-name.netlify.app`

## Step 4: Configure Supabase for Production

### 4.1 Update Site URL

1. Go to Supabase Dashboard > Authentication > URL Configuration
2. Add your Netlify site URL to "Site URL"
3. Add your Netlify site URL to "Redirect URLs"

### 4.2 Enable Real-time

1. Go to Database > Replication in Supabase dashboard
2. Enable real-time for the following tables:
   - `teams`
   - `game_sessions`
   - `game_logs`
   - `team_rankings`
   - `team_scores`
   - `winners_announcements`

### 4.3 Row Level Security

The schema already includes RLS policies, but verify they're enabled:

1. Go to Authentication > Policies
2. Ensure all tables have the correct policies:
   - Allow all for authenticated users
   - Allow read for anonymous users

## Step 5: Testing the Deployment

### 5.1 Test Admin Panel

1. Visit your Netlify site URL
2. You should see the admin panel
3. Try updating team names
4. Test starting/stopping a game

### 5.2 Test Display Screen

1. Open `/display.html` in a new tab
2. Start a game from the admin panel
3. Verify the display updates in real-time

### 5.3 Test Buzz-in

1. Open `/buzz.html` in a new tab
2. Try buzzing in as a team
3. Verify the admin panel and display update

## Step 6: Custom Domain (Optional)

### 6.1 Add Custom Domain

1. In Netlify dashboard, go to Domain settings
2. Click "Add custom domain"
3. Enter your domain name
4. Follow the DNS configuration instructions

### 6.2 Update Supabase Settings

1. Update the Site URL in Supabase to your custom domain
2. Update environment variables if needed

## Troubleshooting

### Common Issues

1. **Build Failures**
   - Check that all dependencies are in `package.json`
   - Verify Node.js version is 18+
   - Check build logs in Netlify dashboard

2. **Database Connection Issues**
   - Verify Supabase URL and keys are correct
   - Check that the database schema was applied
   - Ensure RLS policies are set up correctly

3. **Real-time Not Working**
   - Verify real-time is enabled for all tables
   - Check browser console for WebSocket errors
   - Ensure Supabase site URL is configured

4. **CORS Issues**
   - Add your Netlify domain to Supabase allowed origins
   - Check that environment variables are set correctly

### Debug Steps

1. Check browser console for errors
2. Check Netlify function logs
3. Check Supabase logs in the dashboard
4. Test API endpoints directly

## Performance Optimization

### 1. Enable Caching

Add to `netlify.toml`:

```toml
[[headers]]
  for = "/static/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000"

[[headers]]
  for = "/*.js"
  [headers.values]
    Cache-Control = "public, max-age=31536000"
```

### 2. Optimize Images

- Use WebP format for images
- Compress images before uploading
- Use appropriate image sizes

### 3. Monitor Performance

- Use Netlify Analytics
- Monitor Supabase usage
- Check Core Web Vitals

## Security Considerations

1. **Environment Variables**
   - Never commit `.env` files
   - Use Netlify's environment variable system
   - Rotate keys regularly

2. **Database Security**
   - Use RLS policies
   - Limit API access
   - Monitor database usage

3. **HTTPS**
   - Netlify provides HTTPS by default
   - Use secure headers
   - Enable HSTS

## Maintenance

### Regular Tasks

1. **Monitor Usage**
   - Check Netlify usage limits
   - Monitor Supabase usage
   - Review error logs

2. **Update Dependencies**
   - Keep npm packages updated
   - Test updates in staging
   - Update Supabase client library

3. **Backup Data**
   - Export database regularly
   - Keep backups of important data
   - Test restore procedures

### Scaling Considerations

1. **Netlify Limits**
   - Function execution time
   - Bandwidth limits
   - Build minutes

2. **Supabase Limits**
   - Database size
   - API requests
   - Real-time connections

3. **Optimization**
   - Use CDN for static assets
   - Optimize database queries
   - Implement caching strategies

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review Netlify and Supabase documentation
3. Check the GitHub repository for issues
4. Contact support if needed

## Additional Resources

- [Netlify Documentation](https://docs.netlify.com/)
- [Supabase Documentation](https://supabase.com/docs)
- [Vite Documentation](https://vitejs.dev/)
- [JavaScript ES6+ Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
