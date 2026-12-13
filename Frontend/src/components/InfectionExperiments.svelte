<script>
	import { onMount } from 'svelte';
	import { user } from '../lib/user.svelte';
	import InfectionBatchForm from './InfectionBatchForm.svelte';
	import { get } from '../lib/api.svelte';
	import InfectionExperimentDisplay from './InfectionExperimentDisplay.svelte';
	import InfectionExperimentForm from './InfectionExperimentForm.svelte';
	import Overlay from './Overlay.svelte';
	import UserDisplay from './UserDisplay.svelte';

	let { displaySample = defaultDisplay, experiment } = $props();
	let samples = $state([]);
	let form = $state(false);

	function defaultDisplay(sample){
		console.log('displaySample(…)',sample);
	}

	function overlayClosed(ev){
		form = false;
	}

	function sampleSaved(sample){
		samples.push(sample);
		form = false;
	}

	async function loadSamples(){
		if (experiment){
			const resp = await get(`infection/experiment/${experiment.id}`);
			if (resp.ok) samples = await resp.json();
		}
	}

	$effect(loadSamples);
</script>

<button onclick={ev => form = true}>Add Infection Sample</button>

{#if form}
<Overlay {overlayClosed}>
	<InfectionExperimentForm {experiment} onSave={sampleSaved} />
</Overlay>
{/if}

<pre>
	<code>
		{JSON.stringify(samples,null,2)}
	</code>
</pre>