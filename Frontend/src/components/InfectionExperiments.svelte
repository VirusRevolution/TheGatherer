<script>
	import { onMount } from 'svelte';
	import { user } from '../lib/user.svelte';
	import InfectionBatchForm from './InfectionBatchForm.svelte';
	import { get } from '../lib/api.svelte';
	import InfectionExperimentDisplay from './InfectionExperimentDisplay.svelte';
	import InfectionExperimentForm from './InfectionExperimentForm.svelte';
	import Overlay from './Overlay.svelte';
	import UserDisplay from './UserDisplay.svelte';

	let { batch, aliquot } = $props();
	let experiments = $state([]);
	let infectionBatches = $state([]);
	let hasBatchDetails = $derived(infectionBatches.some(details => details.batch_number === batch.id));
	let form = $state(null);
	let selected = $state(null);
	let loading = $state(true);
	let message = $state('');

	function usesAliquot(experiment) {
		return experiment.general.aliquot_id === aliquot.id || experiment.samples.some(sample => sample.aliquot_id === aliquot.id);
	}

	async function loadExperiments() {
		try {
			const batchesResponse = await get(`infection/batches/${encodeURIComponent(batch.id)}`);
			if (!batchesResponse.ok) throw new Error();
			infectionBatches = await batchesResponse.json();
			const response = await get('infection');
			if (!response.ok) throw new Error();
			experiments = (await response.json()).filter(usesAliquot);
		} catch {
			message = 'Could not load infection batches or experiments.';
		} finally {
			loading = false;
		}
	}

	function onBatchSave(infectionBatch) {
		infectionBatches.push(infectionBatch);
 	form = null;
	}

	function onSave(experiment) {
		form = null;
		message = '';
		experiments.push(experiment);
	}
	function onSampleSave(experimentId, sample) {
		experiments.find(experiment => experiment.general.id === experimentId)?.samples.push(sample);
	}

	onMount(loadExperiments);
</script>

<h2>Infection experiments</h2>
{#if form === 'batch'}
	<Overlay on_close={() => form = null}>
		<InfectionBatchForm {batch} onSave={onBatchSave} />
	</Overlay>
{:else if form === 'experiment'}
	<Overlay on_close={() => form = null}>
		<InfectionExperimentForm {aliquot} {onSave} />
	</Overlay>
{:else}
	{#if user.is_admin && !hasBatchDetails}
		<button disabled={loading} onclick={() => form = 'batch'}>Add infection batch details</button>
	{/if}
	<button disabled={loading || !hasBatchDetails} onclick={() => form = 'experiment'}>Add infection experiment</button>
	{#if !loading && !hasBatchDetails && !message}<p>Add infection batch details first.</p>{/if}
{/if}
{#if message}<p role="status">{message}</p>{/if}
<table>
	<thead><tr><th>ID</th><th>Title</th><th>Responsible person</th><th>Date</th></tr></thead>
	<tbody>
		{#each experiments as experiment (experiment.general.id)}
			<tr>
				<td><button onclick={() => selected = experiment}>{experiment.general.id}</button></td>
				<td>{experiment.general.title}</td>
				<td><UserDisplay id={experiment.general.responsible_person} /></td>
				<td>{experiment.general.date.replace('T', ' ')}</td>
			</tr>
		{/each}
	</tbody>
</table>

{#if selected}
	<Overlay on_close={() => selected = null}>
		<InfectionExperimentDisplay experiment={selected} {batch} {aliquot} {onSampleSave} />
	</Overlay>
{/if}