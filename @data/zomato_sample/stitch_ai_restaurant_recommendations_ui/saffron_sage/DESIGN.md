---
name: Saffron & Sage
colors:
  surface: '#fcf9f8'
  surface-dim: '#dcd9d9'
  surface-bright: '#fcf9f8'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f6f3f2'
  surface-container: '#f0eded'
  surface-container-high: '#eae7e7'
  surface-container-highest: '#e5e2e1'
  on-surface: '#1c1b1b'
  on-surface-variant: '#5b403b'
  inverse-surface: '#313030'
  inverse-on-surface: '#f3f0ef'
  outline: '#8f706a'
  outline-variant: '#e3beb7'
  surface-tint: '#b5250e'
  primary: '#b5250e'
  on-primary: '#ffffff'
  primary-container: '#ff5a3d'
  on-primary-container: '#5c0800'
  inverse-primary: '#ffb4a5'
  secondary: '#346762'
  on-secondary: '#ffffff'
  secondary-container: '#b8ede6'
  on-secondary-container: '#3b6d68'
  tertiary: '#5f5e59'
  on-tertiary: '#ffffff'
  tertiary-container: '#94928c'
  on-tertiary-container: '#2b2b27'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#ffdad3'
  primary-fixed-dim: '#ffb4a5'
  on-primary-fixed: '#3f0400'
  on-primary-fixed-variant: '#8f1200'
  secondary-fixed: '#b8ede6'
  secondary-fixed-dim: '#9dd0ca'
  on-secondary-fixed: '#00201e'
  on-secondary-fixed-variant: '#194f4a'
  tertiary-fixed: '#e5e2db'
  tertiary-fixed-dim: '#c9c6c0'
  on-tertiary-fixed: '#1c1c18'
  on-tertiary-fixed-variant: '#474742'
  background: '#fcf9f8'
  on-background: '#1c1b1b'
  surface-variant: '#e5e2e1'
typography:
  display:
    fontFamily: Inter
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Inter
    fontSize: 28px
    fontWeight: '700'
    lineHeight: 36px
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  title-lg:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  label-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
    letterSpacing: 0.01em
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.05em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 4px
  xs: 8px
  sm: 16px
  md: 24px
  lg: 32px
  xl: 48px
  container-max: 1200px
  gutter: 20px
  margin-mobile: 16px
---

## Brand & Style
The design system centers on a "Modern Warmth" aesthetic, bridging the gap between clinical AI precision and the sensory delight of dining. It targets discerning food enthusiasts who value transparency and ease of use. 

The visual style is **Corporate / Modern** with a **Tactile** lean, utilizing generous whitespace and soft surfaces to prevent cognitive overload. The interface should feel like a high-end physical menu—substantial, clean, and inviting. The emotional response should be one of "effortless discovery," where the technology feels like a knowledgeable concierge rather than a complex algorithm.

## Colors
This design system uses a palette inspired by organic ingredients. 
- **Primary (Saffron/Coral):** Reserved for high-intent actions like "Book Table" or "View Menu." It provides the heat and energy of the UI.
- **Secondary (Sage/Teal):** Used specifically to denote AI-driven insights, recommendations, and verified data. This creates a psychological "calm" around automated features.
- **Background & Surfaces:** The use of `#FFFDF9` (Off-white) instead of pure white reduces eye strain and reinforces the premium, paper-like quality of the app. 
- **Neutral:** All primary text uses a deep charcoal rather than pure black to maintain softness against the cream background.

## Typography
Inter is utilized for its exceptional legibility and neutral geometric construction, allowing food photography to remain the focal point. 
- **Headlines:** Use tight letter spacing and bold weights to create a sense of authority.
- **Body Text:** Use `body-md` for general descriptions with a comfortable line height (1.5x) to ensure long restaurant descriptions remain readable.
- **AI Labels:** Small labels associated with AI insights should use `label-sm` in all caps to differentiate metadata from editorial content.

## Layout & Spacing
The system follows an **8px linear scale** for consistent vertical rhythm.
- **Grid:** A 12-column fluid grid for desktop with a maximum container width of 1200px. For mobile, use a 4-column grid with 16px side margins.
- **Padding:** Content cards and containers should use a minimum of `md` (24px) internal padding to maintain the "premium" feel of the whitespace.
- **Stacking:** Use `lg` (32px) spacing between distinct content sections (e.g., between "Recommended for You" and "Trending Nearby").

## Elevation & Depth
Hierarchy is achieved through **Tonal Layering** and **Ambient Shadows**.
- **Level 0 (Background):** `#FFFDF9` Cream.
- **Level 1 (Cards/Surfaces):** `#FFFFFF` White with a subtle border `#E5E1DA`.
- **Elevation - Floating:** Use a highly diffused shadow: `0px 10px 30px rgba(26, 26, 26, 0.05)`. This should be used for hovered cards and primary action buttons.
- **AI Context:** Elements powered by AI should have a slight "glow" or secondary-colored tint in their shadow to subtly signal their technical nature.

## Shapes
The shape language is "Friendly Geometry." 
- **Containers:** All primary cards and modal containers use a **16px (rounded-lg)** radius.
- **Buttons:** Use fully rounded (pill) shapes for primary actions to maximize touch-target friendliness and visual distinction.
- **Input Fields:** Use 12px radius to feel slightly more structured than action buttons but softer than the layout cards.

## Components
- **Primary Buttons:** High-contrast Saffron (#FF5A3D) with white text. Pill-shaped. 
- **AI Chips:** Use the Sage/Teal (#4A7C77) at 10% opacity for the background and 100% opacity for the text. Include a small spark icon to denote "AI Insight."
- **Restaurant Cards:** White surface, 16px radius, subtle border. Imagery should be full-bleed at the top with a 2:1 aspect ratio.
- **Input Fields:** Soft cream background (#F4F1EA) when inactive, moving to white with a 2px Saffron border on focus.
- **Review Lists:** Use dividers of 1px `#E5E1DA` with 24px padding between items.
- **Map Markers:** Saffron for the selected restaurant, Grey for others. AI-recommended pins can feature a Sage-colored ring.