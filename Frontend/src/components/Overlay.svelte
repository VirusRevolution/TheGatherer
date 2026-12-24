<script>
    import { setContext } from 'svelte';
    import { draftContext } from '../lib/formDraft.svelte.js';

    let { overlayClosed = ev => {}, fixed = false } = $props();

    let changed = false;
    let draft = $state(null);

    setContext(draftContext, {
        register(form) {
            draft = form;
            changed = false;
            return () => { if (draft === form) draft = null; };
        },
        close: event => overlayClosed(event)
    });

    function markChanged(){
        changed = true;
    }
    function onclick(ev){
        ev.stopPropagation();
        if (draft?.busy) return;
        if ((changed || draft?.hasDraft) && !window.confirm('Discard unsaved changes?')) return;
        if (draft) draft.discard(ev);
        else overlayClosed(ev);
        return false;
    }
</script>

<style>
    .shadow{
        position: absolute;
        top: 0;
        bottom: 0;
        right: 0;
        left: 0;
        background: rgba(0,0,0,0.8);
        backdrop-filter: blur(3px)
    }
    .shadow.fixed{
        position: fixed;
        z-index: 1;
    }
    .shadow.fixed .overlay{
        max-height: calc(100dvh - 7rem);
        max-width: calc(100vw - 1rem);
        overflow: auto;
    }
    .overlay{
	    position: absolute;
	    top: 50%;
	    left: 50%;
	    transform: translateX(-50%) translateY(-50%);
    }
    .actions{
        position: fixed;
        top: 0;
        right: 0;
        margin-top: 10px;
        z-index: 1;
    }
</style>

<div class="shadow" class:fixed>
    <div class="overlay" oninput={markChanged} onchange={markChanged}>
        <slot></slot>
    </div>
</div>
<div class="actions">
    {#if draft}
    <button type="button" disabled={draft.busy} onclick={draft.saveAndExit}>Save &amp; Exit</button>
    {/if}
    <button type="button" disabled={draft?.busy} {onclick}>
        <span class="symbol"></span>
        Close
    </button>
    {#if draft?.error}<p role="alert">{draft.error}</p>{/if}
</div>