<script>
	import { get } from '../lib/api.svelte';

	import Overlay           from './Overlay.svelte';
	import SequencingForm    from './SequencingForm.svelte';

	let { displaySequencing = defaultDisplay, experiment, selected = $bindable() } = $props();
	let sequencing = $state(null);
	let form = $state(false);

	function defaultDisplay(sequencing){
		console.log('displaySequencing(…)',sequencing);
	}

	async function load(){
		const resp = await get(`sequencing/${experiment.id}`);
		if (resp.ok) sequencing = await resp.json();
	}

	async function onclick(){
		await load();
		selected = sequencing;
		displaySequencing(sequencing);
	}

	function overlayClosed(){
		form = false;
	}

	function sequenceSaved(seq){
		sequencing = seq;
	}

	function update(){
		sequencing = null;
		if (experiment) load();
	}


	$effect(update);
</script>
{#if sequencing}
<div {onclick} class={selected==sequencing?'selected':''}>
	<span>Sequencing:</span>
	<span>{sequencing.strategy.sequencer}</span>
</div>
{:else if form}
<Overlay {overlayClosed}>
	<SequencingForm {experiment} onSave={sequenceSaved} />
</Overlay>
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