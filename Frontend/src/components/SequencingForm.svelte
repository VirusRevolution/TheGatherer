<script>
	import UserSelector from './autocomplete/UserSelector.svelte';

	let { batch_id, aliquot_id, onSave } = $props();
	let data = $state({
		id: '',
		name: '',
		description: '',
		responsible_person: ''
	});
	let error = $state('');
	let saving = $state(false);

	function commit(user) {
		data.responsible_person = user.id;
	}

	async function saveExperiment(event) {
		event.preventDefault();
		error = '';
		saving = true;
		try {
			onSave({
				...data,
				batch_id,
				aliquot_id,
				date: new Date().toISOString()
			});
		} catch (err) {
			error = `Could not save sequencing record in this browser: ${err.message}`;
		} finally {
			saving = false;
		}
	}
</script>

<h2>Add sequencing record</h2>
<form onsubmit={saveExperiment}>
	<label for="experiment-id">Experiment ID</label>
	<input id="experiment-id" bind:value={data.id} required />

	<label for="experiment-name">Name</label>
	<input id="experiment-name" bind:value={data.name} required />

	<label for="experiment-description">Description</label>
	<textarea id="experiment-description" bind:value={data.description}></textarea>

	<label for="experiment-responsible-person">Responsible person</label>
	<UserSelector input_id="experiment-responsible-person" {commit} />

	{#if error}
		<p role="alert">{error}</p>
	{/if}
	<button type="submit" disabled={saving || !data.responsible_person}>
		{saving ? 'Saving…' : 'Save sequencing record'}
	</button>
</form>
