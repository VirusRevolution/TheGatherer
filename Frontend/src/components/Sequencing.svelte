<script>
	import { onMount } from 'svelte';

	import Overlay from './Overlay.svelte';
	import SequencingForm from './SequencingForm.svelte';
	import UserDisplay from './UserDisplay.svelte';

	let { aliquot } = $props();
	let experiments = $state([]);
	let show_form = $state(false);
	let error = $state('');

	function storageKey() {
		return `TheGatherer:sequencing:${encodeURIComponent(aliquot.batch_id)}:${encodeURIComponent(aliquot.id)}`;
	}

	function loadExperiments() {
		try {
			experiments = JSON.parse(localStorage.getItem(storageKey()) || '[]');
			if (!Array.isArray(experiments)) throw new Error('Stored sequencing records are not a list.');
			error = '';
		} catch (err) {
			error = `Could not load browser-stored sequencing records: ${err.message}`;
		}
	}

	function onSave(experiment) {
		const updated = [...experiments, experiment];
		localStorage.setItem(storageKey(), JSON.stringify(updated));
		experiments.push(experiment);
		show_form = false;
		error = '';
	}

	function overlayClosed() {
		show_form = false;
	}

	onMount(loadExperiments);
</script>

<h2>Sequencing</h2>
{#if error}
	<p role="alert">{error}</p>
{/if}

{#if experiments.length}
	<table>
		<thead>
			<tr>
				<th>Experiment ID</th>
				<th>Name</th>
				<th>Responsible person</th>
				<th>Date</th>
			</tr>
		</thead>
		<tbody>
			{#each experiments as experiment (experiment.id)}
				<tr>
					<td>{experiment.id}</td>
					<td>{experiment.name}</td>
					<td><UserDisplay id={experiment.responsible_person} /></td>
					<td>{new Date(experiment.date).toLocaleDateString()}</td>
				</tr>
			{/each}
		</tbody>
	</table>
{:else if !error}
	<p>No sequencing records saved in this browser for this aliquot.</p>
{/if}

<button onclick={() => show_form = true}>Add sequencing record</button>

{#if show_form}
	<Overlay {overlayClosed}>
		<SequencingForm
			batch_id={aliquot.batch_id}
			aliquot_id={aliquot.id}
			{onSave}
		/>
	</Overlay>
{/if}
