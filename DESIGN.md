---
name: TFT Assistant
description: A split-screen reference for comparing Teamfight Tactics comps.
colors:
  base: "#1e1e2e"
  mantle: "#181825"
  crust: "#11111b"
  surface0: "#313244"
  surface1: "#45475a"
  surface2: "#585b70"
  text: "#cdd6f4"
  subtext: "#bac2de"
  muted: "#9399b2"
  grey: "#9399b2"
  mauve: "#cba6f7"
  blue: "#89b4fa"
  green: "#a6e3a1"
  yellow: "#f9e2af"
  red: "#f38ba8"
  peach: "#fab387"
typography:
  body:
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif'
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  title:
    fontSize: "22px"
    fontWeight: 700
  tab:
    fontSize: "14px"
    fontWeight: 600
  label:
    fontSize: "11px"
    fontWeight: 700
    letterSpacing: "0.06em"
  caption:
    fontSize: "10.5px"
rounded:
  thumbnail: "3px"
  control: "4px"
  portrait: "6px"
  board: "8px"
  trait: "12px"
spacing:
  portrait: "2px"
  chip: "4px"
  column: "8px"
  gutter: "10px"
  section: "28px"
components:
  tab:
    textColor: "{colors.subtext}"
    typography: "{typography.tab}"
    padding: "4px 12px 6px"
  tab-active:
    textColor: "{colors.text}"
  filter:
    backgroundColor: "{colors.crust}"
    textColor: "{colors.text}"
    rounded: "{rounded.control}"
    padding: "3px 6px"
  filter-chip:
    backgroundColor: "{colors.surface0}"
    rounded: "{rounded.control}"
    padding: "1px 2px 1px 7px"
  save:
    backgroundColor: "{colors.crust}"
    textColor: "{colors.text}"
    rounded: "{rounded.control}"
    padding: "3px 7px"
  stat-kind:
    textColor: "{colors.subtext}"
    backgroundColor: "{colors.crust}"
    rounded: "{rounded.control}"
    padding: "2px 9px"
  stat-kind-active:
    textColor: "{colors.crust}"
    backgroundColor: "{colors.mauve}"
  comp-row:
    height: "36px"
    padding: "4px 10px"
  comp-row-selected:
    backgroundColor: "{colors.surface0}"
  unit-card:
    backgroundColor: "{colors.mantle}"
    rounded: "{rounded.portrait}"
    padding: "6px 10px 6px 6px"
  switch:
    width: "26px"
    height: "14px"
    backgroundColor: "{colors.surface1}"
---

# Design System: TFT Assistant

## Overview

**Creative North Star: "The Coach's Clipboard"**

The list keeps the alternatives in sight while the open sheet explains one comp. A player can follow a portrait from the list to its larger version in Core, then find the same unit beside its items.

The sheet uses closely related tones, compact controls and a single floating shadow for suggestions. Keep the reference quiet enough for the game to hold the player's attention. A change of selection leaves a steady mark that the player can find again after looking away.

**Key Characteristics:**

- A persistent list beside a flexible detail sheet.
- Small portraits for comparison and larger portraits for recognition.
- Aligned figures, short labels and restrained selection marks.

## Colors

Cool dark surfaces frame the game art. Pastel accents carry meaning through their placement.

### Primary

- **Lavanda** (`--mauve`) marks the current tab, selected row, sorted column, focused filter and checked switch. It also draws the trend line.

### Secondary

- **Green** and **Red** mark favorable and unfavorable values. Read the metric first. A lower average placement is better.
- **Tier badges** pair a dark letter with red S, peach A, yellow B or grey C. Red here means the highest tier.
- **Portrait borders** map costs 1 through 5 to grey, green, blue, mauve and yellow. Costs 6 and 7 share peach. A leading trait uses yellow with a dark icon.

### Neutral

- **Azul-noite** (`--base`) fills the detail sheet. Mantle sits behind the list and cards. Crust fills fields, empty board slots and row separators.
- **Gelo** (`--text`) carries names and headings. Subtext carries numbers and secondary controls. Muted labels share their value with the grey cost token.
- **Surface 0** fills hovered and selected rows. Surface 1 outlines fields. Surface 2 strengthens a hovered unit card.

**The Selection Rule.** Move the pointer off a selected row. Its 3px inset stripe must still identify it beside a hovered neighbor.

## Typography

The system sans stack in `body` carries the entire page. The hierarchy uses a few task-specific sizes. The title is about 1.57 times the body size.

### Hierarchy

- **Title** (22px, 700) names the open comp. The Explorer summary uses the same size.
- **Body** (14px, 400, 1.4 line height) sets rows and detail text. Tabs increase weight to 600. Numeric columns use right-aligned tabular figures.
- **Controls** use 12.5px for chips and save fields and 12px for switches and statistic selectors.
- **Labels** (11px, 700, uppercase, 0.06em tracking) mark sections and sortable columns. Unit captions use 10.5px and truncate on one line.

## Layout

The viewport grid holds a list, a draggable 5px divider and the remaining detail width. The list starts at `clamp(260px, 100vw - 525px, var(--full-list))`. The script measures the longest name and adds 626px for the other columns and gutters, or 674px with level-adjusted placement enabled. Dragging can shrink the detail pane to 300px. The panes scroll independently.

The 24px column header aligns with 36px comp rows. Rows use 10px horizontal padding and 8px column gaps. Core portraits sit 2px apart. When the list narrows, columns that wrap below the row are clipped.

The desktop detail pane uses 16px vertical padding, 10px left and 22px right. Fold markers hang in a 1.3em inset. Sections wrap with a 28px column gap and flexible bases of 300px, 480px or 520px. A folded section occupies a full row. In the sampled board, Core and Traits stack at 1366×768 and share a row at 1920×1080.

At 1060px and below, the tabs tighten their horizontal padding. At 640px and below, the list takes the top 40% of the viewport and details use the remaining height. The divider disappears. Maximizing details still hides the list. The Planner keeps room for a two-line match summary in narrow panes so ordinary item selections leave the board in place.

## Elevation & Depth

Tonal changes and fine borders separate persistent content. The suggestion list floats 3px below its field.

### Shadow Vocabulary

- **Suggestions** (`0 8px 24px rgb(0 0 0 / 45%)`) separate matches from the rows underneath.
- **Selection** (`inset 3px 0 0 var(--mauve)`) marks comps, augments and picked statistics.
- **Picked item** (`0 0 0 1px var(--mauve)`) reinforces the matching border without changing dimensions.

## Shapes

Controls and tier badges use 4px corners. Portraits step from 24px squares with a 1px border and 3px radius to 36px or 48px squares with a 2px border and 6px radius. Item icons are 26px squares. Trait pills use a 12px radius. The board has 8px corners and staggered rows of round 38px slots with a 20px offset on even rows.

## Components

- **Navigation** keeps the tab positions steady. Transparent buttons use 4px 12px 6px padding. Hover brightens the label. The current tab colors its reserved 2px underline.
- **Filter and chips** share one wrapping field with 3px 6px padding. Focus turns the border mauve. Keyboard and pointer highlights share the same suggestion fill. Chips leave extra room on the left and turn the remove glyph red on hover.
- **Buttons** keep small actions close to their data. Statistic selectors brighten on hover and invert to dark text on mauve when active. Save uses 3px 7px padding and drops to 40% opacity when disabled.
- **Switches** pair a 26×14px track with a 12px thumb. Checking moves the thumb from left 1px to 13px and changes the colors over 120ms. Keyboard focus adds a 2px mauve outline with a 2px offset.
- **Comp rows** lead with a 22px tier badge, followed by the name, level, core portraits and statistics. A selected row retains the hover fill and adds the stripe.
- **Unit cards** group a portrait and item information with an 8px gap. The 6px corners, 6px padding and 10px right inset stay fixed when the border brightens.

## Do's and Don'ts

### Do:

- **Do** keep the 24px portraits in the list aligned with their 36px rows.
- **Do** pair tier colors with letters and keep comparable figures in tabular numerals.
- **Do** let sections wrap when the detail pane loses width.

### Don't:

- **Don't** use glow or attention-grabbing animation to announce a selection.
- **Don't** give persistent cards the shadow used by filter suggestions.
- **Don't** interpret every red mark as a poor result. Check the badge or metric first.
