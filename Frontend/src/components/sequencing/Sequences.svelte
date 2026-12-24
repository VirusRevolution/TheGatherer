<script>
	import { get } from '../../lib/api.svelte';

	import Form    from './Form.svelte';
	import Overlay from '../Overlay.svelte';

	let { displaySequencing = defaultDisplay, experiment, canEdit, selected = $bindable() } = $props();
	let sequencing = $state(null);
	let form       = $state(false);

	function defaultDisplay(sequencing){
		console.log('displaySequencing(…)',sequencing);
	}

	async function load(){
		const resp = await get(`sequencing/${experiment.id}`);
		if (resp.ok) sequencing = await resp.json();
	}

	async function onclick(){
		selected = sequencing;
		displaySequencing(sequencing);
	}

	function overlayClosed(){
		form = false;
	}

	function sequenceSaved(seq){
		if (sequencing) Object.assign(sequencing, seq);
		else sequencing = seq;
		form = false;
	}

	function update(){
		sequencing = null;
		if (experiment) load();
	}


	$effect(update);
</script>
{#if form}
<Overlay {overlayClosed} fixed={!!sequencing}>
    <Form {experiment} existing={sequencing} onSave={sequenceSaved} />
</Overlay>
{:else if sequencing}
<div {onclick} class={selected==sequencing?'selected':''}>
	<span>Sequencing:</span>
	<span>{sequencing.strategy.sequencer}</span>
</div>
{#if canEdit}<button onclick={() => form = true}>Edit Sequencing Data</button>{/if}
{:else}
<button onclick={ev => form = true}>Add Sequencing Data</button>
{/if}

<!--
<pre>
	<code>
		{JSON.stringify(experiment, null, 2)}
	</code>
</pre>
-->