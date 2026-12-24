<script>
	import { onMount } from 'svelte';
	import { user }    from '../../lib/user.svelte';
	import { get }     from '../../lib/api.svelte';

	import ExperimentForm from './ExperimentForm.svelte';
	import Overlay        from '../Overlay.svelte';
	import UserDisplay     from '../UserDisplay.svelte';

	let { displaySample = defaultDisplay, experiment, canEdit, selected = $bindable() } = $props();
	let samples = $state([]);
	let form    = $state(false);
	let editSample = $state(null);

	function defaultDisplay(sample){
		console.log('displaySample(…)',sample);
	}

	function overlayClosed(){
		form = false;
		editSample = null;
	}

	function select(sample){
		selected = sample;
		displaySample(sample);
	}

	function sampleSaved(sample){
		if (editSample) Object.assign(editSample, sample);
		else samples.push(sample);
		overlayClosed();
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
{#if canEdit}<button onclick={() => editSample = sample}>Edit Infection Sample</button>{/if}
{/each}
{/if}
{#if form || editSample}
<Overlay {overlayClosed} fixed={!!editSample}>
	<ExperimentForm {experiment} sample={editSample} onSave={sampleSaved} />
</Overlay>
{/if}