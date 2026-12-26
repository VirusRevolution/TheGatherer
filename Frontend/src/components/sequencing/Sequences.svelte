<script>
	import { get } from '../../lib/api.svelte';

	import Overlay from '../Overlay.svelte';

	let { displaySequencing = defaultDisplay, experiment, selected = $bindable() } = $props();
	let sequencing = $state(null);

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
{/if}

<!--
<pre>
	<code>
		{JSON.stringify(experiment, null, 2)}
	</code>
</pre>
-->