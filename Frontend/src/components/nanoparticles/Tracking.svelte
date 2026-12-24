<script>
    import { get } from '../../lib/api.svelte';

	import Form    from './Form.svelte';
    import Overlay from '../Overlay.svelte';

    let { displayNPT = defaultDisplay, experiment, canEdit, selected = $bindable() } = $props();
    let nano_part = $state(null);
    let form      = $state(false);

    function defaultDisplay(npt){
        console.log('displayNPT(…)',npt);
    }

    async function load(){
        const resp = await get(`nanoparticle/${experiment.id}`);
        if (resp.ok) nano_part = await resp.json();
    }

    async function onclick(){
        selected = nano_part;
        displayNPT(nano_part);
    }

    function overlayClosed(){
        form = false;
    }

    function sequenceSaved(seq){
        if (nano_part) Object.assign(nano_part, seq);
        else nano_part = seq;
        form = false;
    }

    function update(){
        nano_part = null;
        if (experiment) load();
    }


    $effect(update);
</script>
{#if form}
<Overlay {overlayClosed} fixed={!!nano_part}>
    <Form {experiment} existing={nano_part} onSave={sequenceSaved} />
</Overlay>
{:else if nano_part}
<div {onclick} class={selected==nano_part?'selected':''}>
	<span>Nanoparticle Tracking:</span>
	<span>{nano_part.laser}</span>
</div>
{#if canEdit}<button onclick={() => form = true}>Edit Nanoparticle Tracking Data</button>{/if}
{:else}
<button onclick={ev => form = true}>Add Nanoparticle Tracking Data</button>
{/if}

<!--
<pre>
	<code>
		{JSON.stringify({experiment, nano_part}, null, 2)}
	</code>
</pre>
<!-- -->