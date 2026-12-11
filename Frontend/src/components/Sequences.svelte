<script>
	import { get } from '../lib/api.svelte';

	let { displaySequencing = defaultDisplay, experiment } = $props();
	let sequencing = $state(null);

	function defaultDisplay(sequencing){
		console.log('displaySequencing(…)',sequencing);
	}

	async function load(){
		const resp = await get(`sequencing/${experiment.id}`);
		if (resp.ok) sequencing = await resp.json();
	}

	function onclick(ev){
		displaySequencing(sequencing);
	}

	function update(){
		sequencing = null;
		if (experiment) load();
	}


	$effect(update);
</script>
{#if sequencing}
<div {onclick}>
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