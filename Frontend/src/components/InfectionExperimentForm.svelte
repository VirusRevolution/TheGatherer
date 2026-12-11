<script>
	import { post } from '../lib/api.svelte';
	import { user } from '../lib/user.svelte';
	import UserSelector from './autocomplete/UserSelector.svelte';

	let { aliquot, onSave } = $props();
	let responsiblePerson = $state(null);
	let saving = $state(false);
	let error = $state('');

	async function saveExperiment(event) {
		event.preventDefault();
		if (saving) return;
		const general = Object.fromEntries(new FormData(event.currentTarget));
		saving = true;
		error = '';
		try {
			const response = await post('infection', {
				general: { ...general, aliquot_id: aliquot.id, responsible_person: responsiblePerson?.id ?? user.id },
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
	<span></span>
	<button disabled={saving}>Create experiment</button>
	{#if error}<p class="warn" role="alert">{error}</p>{/if}
</form>

<style>
	form { display: grid; grid-template-columns: 1fr 1fr; }
</style>