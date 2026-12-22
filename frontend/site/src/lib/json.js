// JSON for a `<script type="application/json">` tag: every `<` is written as <, so a string that contains `</script>` or `<!--` (a code
// snippet) cannot end the tag or start a comment. JSON.parse of the result gives back the same value.
export const jsonForScript = (value) => JSON.stringify(value).replace(/</g, '\\u003c');
