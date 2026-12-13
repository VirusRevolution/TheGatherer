<script>
	import { onMount } from 'svelte';
	import { user } from '../lib/user.svelte';
	import InfectionBatchForm from './InfectionBatchForm.svelte';
	import { get } from '../lib/api.svelte';
	import InfectionExperimentDisplay from './InfectionExperimentDisplay.svelte';
	import InfectionExperimentForm from './InfectionExperimentForm.svelte';
	import Overlay from './Overlay.svelte';
	import UserDisplay from './UserDisplay.svelte';

	let { displaySample = defaultDisplay, experiment, selected = $bindable() } = $props();
	let samples = $state([]);
	let form = $state(false);

	function defaultDisplay(sample){
		console.log('displaySample(…)',sample);
	}

	function overlayClosed(ev){
		form = false;
	}

	function select(sample){
		selected = sample;
		displaySample(sample);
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
{#if samples.length}
{#each samples as sample (sample.id)}
<div onclick={ev => select(sample)} class={selected==sample?'selected':''}>
	<span>Infection sample:</span>
	<span>{sample.sample_code}</span>
	<span>{sample.virus.name}</span>
</div>
{/each}
{/if}
{#if form}
<Overlay {overlayClosed}>
	<InfectionExperimentForm {experiment} onSave={sampleSaved} />
</Overlay>
{/if}