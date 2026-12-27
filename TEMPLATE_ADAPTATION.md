# Template adaptation notes

This release adapts the visual language of the supplied 8B Evenkeel website template to the existing Streamlit Engineering & Science Toolkit.

## Design elements carried across
- White page, near-black typography and a single red accent (`#d12a1e`).
- Host Grotesk typography loaded from Google Fonts.
- Oversized, tightly tracked headings and small red section labels.
- Fine grey hairlines, ledger-like content rows and square content surfaces.
- Black pill-shaped primary buttons and restrained hover states.
- Responsive spacing and a reduced-motion-friendly CSS approach.

## Content mapping
- The large opening statement becomes the Toolkit home hero.
- Ledger rows become tool, guide and reference listings.
- The template's client/fee/team/review sections are not copied as literal content. The toolkit has no verified customer testimonials, commercial pricing or named editorial team, so none have been invented.
- Existing formula references, unit conversion, formula calculations, engineering calculators, dimensional checking, articles and exam practice remain in the app.

## Platform note
The supplied template is a standalone HTML page using GSAP and Lenis. This project remains a Streamlit application so the existing calculation and exam workflows continue to work on Streamlit Community Cloud. The template's visual design has therefore been recreated with Streamlit-compatible CSS and components; its original full-screen HTML/GSAP transitions are not reproduced exactly.

## External font
Host Grotesk is loaded from Google Fonts. If external font loading is unavailable, the page falls back to Arial/sans-serif.
