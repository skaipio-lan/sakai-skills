# Offline visual companion

Use this only after the user accepts. Show one visual decision at a time.

1. Copy [the preview template](assets/preview.html) into a private, task-local
   temporary directory outside the checkout. Keep the original unchanged.
2. Replace the example inside `<main>` with the question and two to four
   labelled alternatives. Use the existing styles, native controls and
   simple diagrams. Keep radio buttons in one named group for a single
   choice. Use checkboxes for multiple choices.
3. Use real photos when they matter, as in a photography portfolio. Prefer
   project assets. With the user's permission, search Unsplash and download
   suitable photos to the temporary directory. Embed JPEG, PNG or WebP
   images as base64 data URLs in `<img>` tags with descriptive alt text.
4. Keep the content policy and offline notice intact. Use only inline
   HTML and CSS. Escape any supplied text. Exclude sensitive data, imported
   markup, scripts, links, forms, redirects and external resources.
5. Show the complete page in the host's local preview or provide the
   local HTML file. If neither works, sketch the options in chat.
   Never launch a service, share a session URL or upload the page.
6. Ask the user to reply in chat with their choice and any changes.
   Clicks stay on the page. Only the user's reply confirms a decision.

For revisions, update the temporary preview and show it again. When finished,
remove only the temporary files you created unless the user asks to keep them.
