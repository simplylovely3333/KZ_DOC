---
name: Kazakhstan IP Professional
colors:
  surface: '#f8f9ff'
  surface-dim: '#cbdbf5'
  surface-bright: '#f8f9ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#eff4ff'
  surface-container: '#e5eeff'
  surface-container-high: '#dce9ff'
  surface-container-highest: '#d3e4fe'
  on-surface: '#0b1c30'
  on-surface-variant: '#40484a'
  inverse-surface: '#213145'
  inverse-on-surface: '#eaf1ff'
  outline: '#70787b'
  outline-variant: '#bfc8ca'
  surface-tint: '#2a6673'
  primary: '#00333c'
  on-primary: '#ffffff'
  primary-container: '#004b57'
  on-primary-container: '#81bac8'
  inverse-primary: '#96d0de'
  secondary: '#006970'
  on-secondary: '#ffffff'
  secondary-container: '#7af1fc'
  on-secondary-container: '#006e75'
  tertiary: '#482401'
  on-tertiary: '#ffffff'
  tertiary-container: '#633a14'
  on-tertiary-container: '#dfa576'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#b2ecfa'
  primary-fixed-dim: '#96d0de'
  on-primary-fixed: '#001f25'
  on-primary-fixed-variant: '#064e5a'
  secondary-fixed: '#7df4ff'
  secondary-fixed-dim: '#5dd8e2'
  on-secondary-fixed: '#002022'
  on-secondary-fixed-variant: '#004f54'
  tertiary-fixed: '#ffdcc3'
  tertiary-fixed-dim: '#f7ba89'
  on-tertiary-fixed: '#2f1500'
  on-tertiary-fixed-variant: '#663d17'
  background: '#f8f9ff'
  on-background: '#0b1c30'
  surface-variant: '#d3e4fe'
  surface-off-white: '#F8FAFC'
  border-subtle: '#E2E8F0'
  success-teal: '#0D9488'
  text-dark: '#0F172A'
typography:
  headline-xl:
    fontFamily: Inter
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-xl-mobile:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Inter
    fontSize: 30px
    fontWeight: '600'
    lineHeight: 38px
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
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
  label-sm:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
    letterSpacing: 0.01em
  label-xs:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  margin-mobile: 1.25rem
  margin-desktop: 5rem
  gutter: 1.5rem
  container-max: 1200px
  stack-sm: 0.5rem
  stack-md: 1.5rem
  stack-lg: 3rem
---

## Brand & Style
The design system focuses on creating a high-trust, utility-first environment for Kazakhstani entrepreneurs. The brand personality is professional, efficient, and culturally inclusive, bridging the gap between bureaucratic necessity and modern digital ease. 

The aesthetic is **Corporate / Modern**, leaning heavily into a "Utility-Plus" approach. It prioritizes clarity and high-contrast readability to ensure that legal documents can be generated and reviewed on-the-go without friction. The visual language is intentional and systematic, evoking the reliability of an institutional tool with the speed of a modern SaaS application. Emphasis is placed on bilingual clarity, ensuring both Russian and Kazakh scripts are treated with equal typographic hierarchy.

## Colors
This design system utilizes a sophisticated palette of **Deep Teal** and **Slate Grays** to establish a "Trust Anchor." 

- **Primary (#004B57):** A deep, authoritative teal used for primary actions, headers, and key branding moments. It provides the necessary gravitas for a legal/financial tool.
- **Secondary (#00A3AD):** A brighter, energetic teal used sparingly for accents, active states, and highlighting specific document types.
- **Backgrounds:** The interface relies on a clean white base with `#F8FAFC` (Off-white) used for sectional backgrounds and container fills to reduce eye strain.
- **High Contrast:** All text must meet a minimum 4.5:1 contrast ratio against backgrounds to ensure readability for users in various lighting conditions.

## Typography
The system uses **Inter** for all roles. Inter provides exceptional legibility for the Cyrillic alphabet, which is crucial for Russian and Kazakh text. 

The hierarchy is built on a tight scale to maintain a professional, information-dense look. **Headlines** use a tighter letter spacing to appear more authoritative. **Labels** use a medium weight to stand out during form entry, while **Body** text is kept at a generous line height (1.5x) to facilitate the reading of legal terms. Bilingual elements should be styled with the primary language in bold or a darker shade of gray, and the secondary language in a slightly lighter tint of the same color to maintain a clean visual flow.

## Layout & Spacing
The layout follows a **Fluid Grid** model with a mobile-first priority. 

- **Mobile (<768px):** A single-column layout with 20px (1.25rem) margins. Elements like document cards stack vertically to provide large hit targets.
- **Desktop (>1024px):** A 12-column grid with a maximum container width of 1200px. Gutters are fixed at 24px (1.5rem) to ensure clear separation between form inputs and information cards.
- **Spacing Rhythm:** Vertical spacing follows an 8px base unit. Component internal padding is typically 16px or 24px to ensure a "breathable" but structured feel.

## Elevation & Depth
To maintain a modern and professional feel, this design system avoids heavy shadows, instead using **Tonal Layers** and **Low-Contrast Outlines**.

- **Level 0 (Base):** Off-white background (#F8FAFC).
- **Level 1 (Cards):** Pure white surface with a 1px solid border (#E2E8F0). This is used for document selection cards and form containers.
- **Level 2 (Active/Hover):** When a card is selected or hovered, it gains a subtle ambient shadow (0px 4px 12px rgba(0, 75, 87, 0.08)) and the border color shifts to the primary teal.
- **Overlays:** Modals and tooltips use a slightly more pronounced shadow to distinguish them from the document generation surface.

## Shapes
The shape language is **Soft (0.25rem)**. This subtle rounding keeps the UI feeling modern and approachable without sacrificing the "serious" nature required for legal document generation. 

Buttons and input fields use the base 4px (0.25rem) radius. Document preview cards and large containers use `rounded-lg` (8px) to create a clear visual distinction between small UI elements and major content blocks. This consistent geometry provides a sense of precision and order.

## Components
- **Document Cards:** Used for selecting the "Invoice," "Work Act," or "Service Contract." These cards feature a primary teal icon, a bold headline in both languages, and a short description. They use a 1px border that thickens to 2px on selection.
- **Primary Buttons:** High-contrast, solid fill (#004B57) with white text. Buttons should be full-width on mobile for easy thumb access.
- **Input Fields:** Clean, white background with a subtle border. On focus, the border transitions to a 2px primary teal stroke with no glow. Labels are always visible above the field (never just placeholders).
- **Bilingual Toggle:** A segmented control or pill-shaped switch that allows users to toggle the interface language globally, while keeping document content distinct.
- **Status Chips:** Small, low-saturation labels (e.g., "Draft", "Ready for PDF") using secondary colors to indicate the state of document completion.
- **Progress Stepper:** A minimal line-and-dot indicator at the top of the screen to guide the user through the multi-step process of IP data entry and document generation.