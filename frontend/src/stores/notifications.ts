import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useNotificationsStore = defineStore('notifications', () => {
  const newBookingsCount = ref(0)

  function setNewBookings(count: number) {
    newBookingsCount.value = count
  }

  return { newBookingsCount, setNewBookings }
})
