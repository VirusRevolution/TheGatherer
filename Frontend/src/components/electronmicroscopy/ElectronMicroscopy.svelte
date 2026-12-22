<script>
    import { get } from '../../lib/api.svelte';

    import Form from './Form.svelte';
    import Overlay from '../Overlay.svelte';

    let { displayEM = defaultDisplay, experiment, selected = $bindable() } = $props();
    let em = $state(null);
    let form = $state(false);

    function defaultDisplay(record) {
        console.log('displayEM(…)', record);
    }

    async function load() {
        const expId = encodeURIComponent(experiment.id);
        const [prepResp, imagingResp] = await Promise.all([
            get(`electronmicroscopy/${expId}/preparation`),
            get(`electronmicroscopy/${expId}/imaging`),
        ]);
        const preparation = prepResp.ok ? await prepResp.json() : null;
        const imaging = imagingResp.ok ? await imagingResp.json() : null;
        if (preparation || imaging) {
            em = {
                experiment_id: experiment.id,
                preparation,
                imaging,
            };
        }
    }

    function onclick() {
        selected = em;
        displayEM(em);
    }

    function overlayClosed() {
        form = false;
    }

    function emSaved(record) {
        em = record;
        form = false;
    }

    function update() {
        em = null;
        if (experiment) load();
    }

    $effect(update);
</script>

{#if em}
<div {onclick} class={selected == em ? 'selected' : ''}>
    <span>Electron Microscopy:</span>
    <span>{em.imaging?.instrument ?? 'Sample Preparation'}</span>
</div>
{:else if form}
<Overlay {overlayClosed}>
    <Form {experiment} onSave={emSaved} />
</Overlay>
{:else}
<button onclick={ev => form = true}>Add Electron Microscopy Data</button>
{/if}

