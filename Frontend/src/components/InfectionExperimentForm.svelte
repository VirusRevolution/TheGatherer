<script>
	import { post } from '../lib/api.svelte';
	import { user } from '../lib/user.svelte';
	import UserSelector from './autocomplete/UserSelector.svelte';

	let { batch, infectionBatches, onSave } = $props();
	let responsiblePerson = $state(null);
	let saving = $state(false);
	let error = $state('');

	async function saveExperiment(event) {
		event.preventDefault();
		if (saving) return;
		const { batch_id, sample_code, virus_name, ...general } =
			Object.fromEntries(new FormData(event.currentTarget));
		saving = true;
		error = '';
		try {
			const response = await post('infection', {
				general: { ...general, responsible_person: responsiblePerson?.id ?? user.id },
				samples: [{ batch_id, sample_code, virus_name }],
			});
			if (!response.ok) throw new Error(`Could not save experiment (${response.status}).`);
			onSave(await response.json());
		} catch (cause) {
			error = cause.message;
		} finally {
			saving = false;
		}
	}
</script>

<h1>Add infection experiment</h1>
<form onsubmit={saveExperiment} onkeydown={ev => {if (ev.key === 'Enter' && ev.target.closest('[data-user-selector]')) ev.preventDefault();}}>
	<label for="infection-id">ID</label>
	<input id="infection-id" name="id" maxlength="64" required />
	<label for="infection-title">Title</label>
	<input id="infection-title" name="title" maxlength="255" required />
	<label for="infection-description">Description</label>
	<textarea id="infection-description" name="description" required></textarea>
	<label for="infection-date">Date</label>
	<input id="infection-date" name="date" type="datetime-local" required />
	<span>Responsible person</span>
	{#if user.is_admin}
		<div data-user-selector>
			<UserSelector bind:user={responsiblePerson} />
		</div>
	{:else}
		<span>{user.name}</span>
	{/if}
	<label for="infection-batch">Infection batch number for {batch.id}</label>
	<select id="infection-batch" name="batch_id" required>
		{#each infectionBatches as infectionBatch (infectionBatch.batch_number)}
			<option value={infectionBatch.batch_number}>{infectionBatch.batch_number}</option>
		{/each}
	</select>
	<label for="infection-sample">Sample code</label>
	<input id="infection-sample" name="sample_code" maxlength="255" required />
	<label for="infection-virus">Virus</label>
	<input id="infection-virus" name="virus_name" value={batch.virus} maxlength="255" required />
	<span></span>
	<button disabled={saving}>Create experiment</button>
	{#if error}<p class="warn" role="alert">{error}</p>{/if}
</form>

<style>
	form { display: grid; grid-template-columns: 1fr 1fr; }
</style>