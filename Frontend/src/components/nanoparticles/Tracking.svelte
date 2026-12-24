<script>
    import { onMount } from 'svelte';
    import { get } from '../../lib/api.svelte';

	import Form    from './Form.svelte';
    import Overlay from '../Overlay.svelte';

    let { displayNPT = defaultDisplay, experiment, canEdit, selected = $bindable() } = $props();
    let nano_part = $state(null);
    let form      = $state(false);

    let missing = $state(false);

    function defaultDisplay(npt){
        console.log('displayNPT(…)',npt);
    }

    async function load(){
        const resp = await get(`nanoparticle/${experiment.id}`);
        if (resp.ok) nano_part = await resp.json();
        else missing = resp.status === 404;
    }

    async function onclick(){
        selected = nano_part;
        displayNPT(nano_part);
    }

    function overlayClosed(){
        form = false;
    }

    function sequenceSaved(seq){
        if (nano_part) Object.assign(nano_part, seq);
        else nano_part = seq;
        form = false;
    }

    onMount(load);
</script>

<tr>
    <th scope="row">Nano particle tracking experiment</th>
    <td>
        <button disabled={!canEdit || !missing || !!nano_part} onclick={() => form = true}>Add Nanoparticle Tracking Data</button>
    </td>
    <td>
        <button disabled={!canEdit || !nano_part} onclick={() => form = true}>Edit Nanoparticle Tracking Data</button>
        {#if form}
        <Overlay {overlayClosed} fixed>
            <Form {experiment} existing={nano_part} onSave={sequenceSaved} />
        </Overlay>
        {/if}
    </td>
    <td class="row-records">
        {#if nano_part}
        <button class:selected={selected === nano_part} {onclick}>Nanoparticle Tracking: {nano_part.laser}</button>
        {/if}
    </td>
</tr>
