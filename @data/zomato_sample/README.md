# Frontend design source (Google Stitch)

**Used by:** [implementation-plan.md](../implementation-plan.md) **Phase 8** (start here for the other app).

Single-page UI mockups for the Vercel React/Next frontend. Implement `frontend/` to match these screens and the **Saffron & Sage** design system. Do not invent extra pages (no login, maps, or restaurant-detail route). Streamlit in `ui/` is a separate local demo — do not restyle it for Vercel.

**Design system:** [stitch_ai_restaurant_recommendations_ui/saffron_sage/DESIGN.md](./stitch_ai_restaurant_recommendations_ui/saffron_sage/DESIGN.md)

| State | Folder | Assets |
|---|---|---|
| Idle / first visit | `stitch_ai_restaurant_recommendations_ui/idle_state_desktop/` | `screen.png`, `code.html` |
| Loading | `stitch_ai_restaurant_recommendations_ui/loading_state_desktop/` | `screen.png`, `code.html` |
| Success (desktop) | `stitch_ai_restaurant_recommendations_ui/success_results_desktop/` | `screen.png`, `code.html` |
| Success (mobile) | `stitch_ai_restaurant_recommendations_ui/success_results_mobile/` | `screen.png`, `code.html` |
| Fallback (AI unavailable) | `stitch_ai_restaurant_recommendations_ui/fallback_state_desktop/` | `screen.png`, `code.html` |
| Empty results | `stitch_ai_restaurant_recommendations_ui/empty_results_desktop/` | `screen.png`, `code.html` |
| Errors | `stitch_ai_restaurant_recommendations_ui/error_states_desktop/` | `screen.png`, `code.html` |

Each state is the same page (preference form + results canvas), not a separate route.
