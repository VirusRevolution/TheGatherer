<script>
	import { get, post } from '../lib/api.svelte';
	import Autocomplete from './autocomplete/Input.svelte';
    import UserDisplay from './UserDisplay.svelte';
    import UserSelector from './autocomplete/UserSelector.svelte';

	let { batch } = $props();
	let aliquots = $state([]);

	let new_aliquot = $state({
		id : "",
		responsible_person : ""
	});

    function commit(user){
        new_aliquot.responsible_person = user.email;
    }

	async function createAliquot(ev){
		const resp = await post(`batch/${batch.id}/aliquots`, new_aliquot);
		if (resp.ok) aliquots.push(await resp.json())
		// TODO: error handling
	}

	async function loadAliquots(){
		const resp = await get(`batch/${batch.id}/aliquots`);
		if (resp.ok) aliquots = await resp.json();
		// TODO: error handling
	}

	$effect(loadAliquots);
</script>

<style>
	table{
		float:right;
	}
	h2{
		margin: 0;
	}
</style>

<h2>Aliquots of {batch.id}</h2>
<table>
	<thead>
		<tr>
			<th>ID</th>
			<th>Responsible person</th>
			<th>Created at</th>
		</tr>
	</thead>
	<tbody>
		<tr>
			<td>
				<Autocomplete bind:value={new_aliquot.id} editable={true} />
			</td>
			<td>
				<UserSelector {commit} />
			</td>
			<td>
				<button onclick={createAliquot}>Create new aliquot</button>
			</td>
		</tr>
	    {#each aliquots as aliquot, i}
		<tr>
			<td>{aliquot.id}</td>
			<td>
				<UserDisplay id={aliquot.responsible_person} />
			</td>
			<td>{aliquot.creation_time}</td>
		</tr>
		{/each}
	</tbody>
</table>