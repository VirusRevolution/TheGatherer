<script>
	import { get, post } from '../lib/api.svelte';
    import { user }      from '../lib/user.svelte';

    import Autocomplete   from './autocomplete/Input.svelte';
    import AutoForm       from './AutoForm.svelte';
    import Overlay        from './Overlay.svelte';
    import UserDisplay    from './UserDisplay.svelte';
    import UserSelector   from './autocomplete/UserSelector.svelte';

    let { batch, selected = $bindable() } = $props();
    let aliquots = $state([]);
    let show_aliquot_form = $state(false);
    let template = $derived({ Aliquot:{ batch:batch.id, experiments:[] }});

	let new_aliquot = $state({
		id : "",
		responsible_person : ""
	});

    function commit(user){
        new_aliquot.responsible_person = user.id;
    }

    async function createAliquot(ev){
	const resp = await post(`batch/${batch.id}/aliquots`, new_aliquot);
	if (resp.ok) aliquots.push(await resp.json())
	// TODO: error handling
    }

    function hideAliquotForm(ev){
		show_aliquot_form = false;
    }

    async function loadAliquots(){
	const resp = await get(`batch/${batch.id}/aliquots`);
	if (resp.ok) aliquots = await resp.json();
	// TODO: error handling
    }

    function overlayClosed(ev){
        selected = null;
        show_aliquot_form = null;
    }

    function onSave(aliquot){
        console.log('added',{aliquot});
        aliquots.push(aliquot);
        show_aliquot_form = false;
    }

    async function saveAliquot(data){
		const resp = await post(`batch/${batch.id}/aliquots`, data.Aliquot);
		if (resp.ok) onSave(await resp.json());
    }

    function selectAliquot(aliquot){
	    selected = aliquot;
    }

    function showAliquotForm(ev){
		show_aliquot_form = true;
    }

    $effect(loadAliquots);
</script>

<h2>Aliquots</h2>
{#if user.is_admin}
{#if show_aliquot_form}
<Overlay {overlayClosed}>
	<AutoForm button="Create new aliquot" model_names="Aliquot" onSave={saveAliquot} {template} title="New Aliquot" />
</Overlay>
{:else}
<button onclick={showAliquotForm}>Add Aliquot</button>
{/if}
{/if}
<table>
	<thead>
		<tr>
			<th>ID</th>
			<th>Responsible person</th>
			<th>Created at</th>
		</tr>
	</thead>
	<tbody>
	    {#each aliquots as aliquot, i}
	    <tr onclick={ev => selectAliquot(aliquot)} class={selected && selected.id == aliquot.id?'selected':''}>
			<td>{aliquot.id}</td>
			<td>
				<UserDisplay id={aliquot.responsible_person} />
			</td>
			<td>{aliquot.creation_time}</td>
		</tr>
		{/each}
	</tbody>
</table>
