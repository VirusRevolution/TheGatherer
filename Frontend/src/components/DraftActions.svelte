<script>
    let { draft } = $props();

    function discard(event) {
        if (window.confirm('Discard unsaved changes?')) draft.discard(event);
    }
</script>

<button type="button" disabled={draft.busy} onclick={draft.saveAndExit}>Save &amp; Exit</button>
{#if draft.hasDraft}
<button type="button" disabled={draft.busy} onclick={discard}>Discard draft</button>
{/if}
{#if draft.error}<p role="alert">{draft.error}</p>{/if}
