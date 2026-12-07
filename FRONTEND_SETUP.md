# Proofr Frontend - Setup Guide

## 🚀 Quick Start

This modern SaaS landing page showcases the Proofr platform with beautiful animations, the FlashlightText spotlight effect, and a smooth light-to-dark gradient background.

### Prerequisites

- **Node.js 18+** (Download from [nodejs.org](https://nodejs.org/))
- **npm** (comes with Node.js)

### Installation Steps

1. **Navigate to the frontend directory:**
   ```powershell
   cd "c:\Users\Arthav jain\Downloads\proofr\frontend"
   ```

2. **Install dependencies:**
   ```powershell
   npm install
   ```

3. **Start the development server:**
   ```powershell
   npm run dev
   ```

4. **Open your browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

## 🎨 Design Features

### 1. **Light-to-Dark Gradient Background**
   - Smooth transition from white → light gray → dark slate
   - Three animated gradient orbs (blue, purple, indigo)
   - Each orb moves independently with different speeds and patterns
   - Subtle noise texture overlay for added depth

### 2. **FlashlightText Component**
   - Interactive spotlight effect that follows your cursor
   - Used on the hero headline: "India's most promising startups"
   - Text appears dimmed (gray) until you hover over it
   - Spotlight reveals the bright blue color
   - Smooth spring animations

### 3. **Modern UI Elements**
   - **Glassmorphism navbar** with backdrop blur
   - **Gradient buttons** with shadow and hover effects
   - **Animated feature cards** that lift on hover
   - **Dark gradient stats section** with decorative background orbs
   - **Trust indicators** with icons and labels

### 4. **Typography**
   - **Cal Sans** - Modern display font for headlines
   - **Inter** - Clean sans-serif for body text
   - Responsive font sizes using clamp()

### 5. **Animations**
   - Framer Motion for smooth, professional animations
   - Staggered entrance animations
   - Hover effects on interactive elements
   - Scroll-triggered animations (appear on view)

## 📁 Project Structure

```
frontend/
├── app/
│   ├── globals.css          # Global styles, fonts, Tailwind directives
│   ├── layout.tsx           # Root layout with metadata
│   └── page.tsx             # Home page (assembles all components)
│
├── components/
│   ├── FlashlightText.tsx   # ✨ Spotlight text effect component
│   ├── GradientBackground.tsx # 🎨 Animated gradient + orbs
│   ├── Navbar.tsx           # Navigation with glassmorphism
│   ├── Hero.tsx             # Hero section with FlashlightText
│   ├── Features.tsx         # 6 feature cards + 3 value cards
│   ├── Stats.tsx            # Dark section with 4 stats
│   └── Footer.tsx           # Footer with links and social icons
│
├── package.json             # Dependencies and scripts
├── tailwind.config.ts       # Tailwind configuration
├── tsconfig.json            # TypeScript configuration
└── next.config.mjs          # Next.js configuration
```

## 🛠️ Key Technologies

| Technology | Purpose |
|------------|---------|
| **Next.js 14** | React framework with App Router |
| **TypeScript** | Type safety |
| **Tailwind CSS** | Utility-first styling |
| **Framer Motion** | Professional animations |
| **Lucide React** | Beautiful icon library |
| **Cal Sans** | Modern display typography |
| **Inter** | Body text typography |

## 🎯 Sections Overview

### 1. **Navbar**
- Fixed position with blur background
- Logo + navigation links
- "Sign in" and "Try it out" CTA buttons
- Mobile-responsive with hamburger menu

### 2. **Hero Section**
- Badge with "Smart outreach for India's startup ecosystem"
- Large headline with gradient text
- **FlashlightText** on the main tagline
- Subheadline explaining the value prop
- Two CTA buttons: "Start for free" and "Watch demo"
- Trust indicators: 250+ Verified Startups, GDPR Compliant, AI-Powered

### 3. **Features Section**
- "How Proofr Works" heading
- 6 feature cards in a responsive grid:
  1. Upload Your Background
  2. AI-Powered Matching
  3. Find the Right People
  4. Personalized Drafts
  5. Review Before Sending
  6. Track Your Outreach
- Each card has a gradient icon and hover effect
- "Built on Values" subsection with 3 value propositions

### 4. **Stats Section**
- Dark gradient background (slate-900)
- Decorative gradient orbs
- 4 key metrics:
  - 250+ Verified Startups
  - 500+ Founder Emails
  - 3s Polite Crawling
  - 60% Match Accuracy

### 5. **Footer**
- Brand section with logo
- Product, Company, and Connect links
- Social media icons (Twitter, GitHub, LinkedIn, Mail)
- Copyright and status links

## 🎨 Customization Guide

### Change Colors

Edit `tailwind.config.ts`:

```typescript
theme: {
  extend: {
    colors: {
      // Add your custom colors here
    }
  }
}
```

### Modify Gradient Background

Edit `components/GradientBackground.tsx`:

```typescript
// Main gradient
className="absolute inset-0 bg-gradient-to-b from-white via-slate-50 to-slate-900"

// Orb colors and sizes
className="... bg-blue-500/20 ..."  // Change blue-500 to any color
```

### Adjust FlashlightText Settings

In `components/Hero.tsx`:

```typescript
<FlashlightText
  brightColor="#3b82f6"    // Bright color (blue)
  dimColor="#94a3b8"       // Dim color (gray)
  maskSize={200}           // Spotlight radius
  intensity={15}           // Core intensity (10-100)
/>
```

### Change Fonts

Edit `app/globals.css` to import different Google Fonts:

```css
@import url('https://fonts.googleapis.com/css2?family=YourFont:wght@400;700&display=swap');
```

Then update `tailwind.config.ts`:

```typescript
fontFamily: {
  sans: ['YourFont', 'sans-serif'],
}
```

## 🚢 Build for Production

```powershell
npm run build
npm run start
```

This creates an optimized production build and starts the server on port 3000.

## 📱 Responsive Design

The layout automatically adapts to different screen sizes:

- **Mobile (< 640px)**: Single column, stacked elements
- **Tablet (640px - 1024px)**: 2-column grid for features
- **Desktop (> 1024px)**: 3-column grid, full navigation

## 🎭 Animation Features

All animations use Framer Motion:

- **Entrance animations**: Elements fade in and slide up when page loads
- **Scroll animations**: Elements animate when scrolled into view
- **Hover effects**: Cards lift, buttons scale, text colors change
- **Respects user preferences**: Reduced motion support

## 📊 Based on Methodology

This frontend is built based on the Proofr Assignment Methodology Doc, which outlines:

- 5-step user journey (Upload → Find → Review → Send → Track)
- 250+ verified Indian startups
- AI-powered matching
- Email verification with confidence labels
- Respectful outreach principles

## 🐛 Troubleshooting

### Port already in use
```powershell
# Kill the process on port 3000
npx kill-port 3000
npm run dev
```

### Module not found errors
```powershell
# Clean install
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json
npm install
```

### Styles not updating
```powershell
# Clear Next.js cache
Remove-Item -Recurse -Force .next
npm run dev
```

## 📝 Notes

- The FlashlightText component is client-side only (`"use client"`)
- All animations respect `prefers-reduced-motion`
- Images are optimized with Next.js Image component
- The site is fully SEO-optimized with proper metadata

## 🎉 You're All Set!

Your modern SaaS landing page is ready. The FlashlightText effect works best on desktop with a mouse/trackpad for the full cursor-following experience.

For questions or modifications, refer to the component files in the `components/` directory.
