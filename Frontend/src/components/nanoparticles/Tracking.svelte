<script>
    import { get } from '../../lib/api.svelte';

	import Form    from './Form.svelte';
    import Overlay from '../Overlay.svelte';

    let { displayNPT = defaultDisplay, experiment, selected = $bindable() } = $props();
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
        nano_part = seq;
    }

    function update(){
        nano_part = null;
        if (experiment) load();
    }


    $effect(update);
</script>
{#if nano_part}
<div {onclick} class={selected==nano_part?'selected':''}>
	<span>Nanoparticle Tracking:</span>
	<span>{nano_part.laser}</span>
</div>
{:else if form}
<Overlay {overlayClosed}>
	<Form {experiment} onSave={sequenceSaved} />
</Overlay>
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